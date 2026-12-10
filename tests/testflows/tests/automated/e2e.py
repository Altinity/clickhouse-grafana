from testflows.core import *
from steps.delay import delay
from testflows.asserts import error


import steps.actions as actions
import steps.panel.view as panel
import steps.dashboard.view as dashboard
import steps.dashboards.view as dashboards
import steps.panel.sql_editor.view as sql_editor
import steps.connections.datasources.view as datasources
import steps.connections.datasources.new.view as datasources_new
import steps.connections.datasources.altinity_edit.view as datasources_altinity_edit

from requirements.requirements import *


@TestScenario
def gh_play_check(self):
    """Check that gh-play data source works correctly."""

    with When("I go to clickhouse dashboard"):
        dashboards.open_dashboard(dashboard_name="dashboard-gh-play")


    with Then("I check gh-play datasource works correctly"):
        for attempt in retries(delay=5, timeout=50):
            with attempt:
                with delay():
                    with Then("I take screenshot of Coverage CI checks per day panel"):
                        dashboard.take_screenshot_for_panel(panel_name="Coverage CI checks per day", screenshot_name="gh-play_panel")

                with delay():
                    with Then("I check graph contains data"):
                        assert actions.check_screenshot_contains_green(screenshot_name="gh-play_panel") is True, error()


@TestCheck
def check_queries(self):
    """Go to SQL editor and check queries,"""
    with By("clicking go to sql editor button"):
        with delay():
            panel.go_to_sql_editor(query_name='A')
            panel.go_to_sql_editor(query_name='B')
    with By("clicking show generated sql button"):
        with delay():
            sql_editor.click_show_generated_sql_button(query_name='A')
            sql_editor.click_show_generated_sql_button(query_name='B')
    with By("checking that reformatted queries contains actual queries"):
        with delay():
            assert 'SELECT now(), 1' in sql_editor.get_reformatted_query(query_name='A'), error()
            assert 'SELECT now(), 1' in sql_editor.get_reformatted_query(query_name='B'), error()


@TestScenario
def mixed_data_sources(self):
    """Check that grafana plugin supports mixed data sources."""

    scenario = current()

    with When("I create the first new altinity datasource"):
        actions.create_new_altinity_datasource(datasource_name='mixed_1', url="http://clickhouse:8123")

    with When("I create the second new altinity datasource"):
        actions.create_new_altinity_datasource(datasource_name='mixed_2', url="http://clickhouse:8123")

    with Given("I create new dashboard"):
        actions.create_dashboard(dashboard_name="mixed")

    with When("I add visualization for panel"):
        dashboard.add_visualization()


    with When("I select datasource"):
        with delay():
            # Grafana 13.4 removed the -- Mixed -- pseudo data source from the
            # panel level picker, and without a panel level data source the query
            # editor refuses to add a second query at all, so there is nothing
            # left for this scenario to drive on those versions.
            if not panel.select_mixed_datasource_or_skip():
                # leave the panel editor, the panel was only ever added to
                # get to this picker, and the cleanup expects a dashboard view
                panel.click_discard_button()
                # skip() would only skip this step, and the rest of the
                # scenario would then fail on a query that was never added
                scenario.terminate(
                    reason="Grafana removed panel level mixed data sources",
                )
                return

    with When("I add query"):
        with delay():
            panel.click_add_query_button()

    with When("I change datasource for the first query"):
        with delay():
            panel.enter_data_source_for_query(query_name='A', datasource_name='mixed_1')

    with When("I change datasource for the second query"):
        with delay():
            panel.enter_data_source_for_query(query_name='B', datasource_name='mixed_2')

    with When("I open SQL editor"):
        with delay():
            panel.go_to_sql_editor(query_name='A')
            panel.go_to_sql_editor(query_name='B')

    with Then("I enter the first query"):
        with delay():
            panel.enter_sql_editor_input(query_name='A', query='SELECT now(), 1')

    with Then("I enter the second query"):
        with delay():
            panel.enter_sql_editor_input(query_name='B', query='SELECT now(), 1')

    with When("I click on the visualization to see the result"):
        with delay():
            panel.click_on_the_visualization()

    with Then("I click save button"):
        with delay():
            panel.save_dashboard()

    with Then("I open dashboard view"):
        with delay():
            dashboards.open_dashboard(dashboard_name="mixed")

    with Then("I go to panel edit the first time"):
        with delay():
            dashboard.open_panel(panel_name='New panel')

    with Then("I check queries the first time"):
        check_queries()

    with Then("I click discard button"):
        with delay():
            panel.click_discard_button()

    with Then("I go to panel edit the second time"):
        with delay():
            dashboard.open_panel(panel_name='New panel')

    with Then("I check queries the second time"):
        check_queries()


@TestScenario
@Requirements(RQ_SRS_Plugin_DataSourceSetupView_DefaultValuesToggle("1.0"),)
def default_values_not_affect_url_textfield(self):
    """Check that default values not affect to url textfield in datasource setup."""

    with When("I open create new datasource view"):
        with delay():
            datasources_new.open_add_new_datasource_endpoint()

    with And("I click new altinity grafana plugin"):
        with delay():
            datasources_new.click_new_altinity_plugin_datasource()

    with And("I enter url"):
        with delay():
            datasources_altinity_edit.enter_url_into_url_field(url="http://clickhouse:8123")

    with And("I enter datasource name"):
        with delay():
            datasources_altinity_edit.enter_name_into_name_field(datasource_name="default_values_not_affect_url_textfield")

    with And("I click save and test button"):
        with delay():
            datasources_altinity_edit.click_save_and_test_button()

    with And("I click `Use default values toggle`"):
        with delay():
            datasources_altinity_edit.click_use_default_values_toggle()

    with And("I click use post method toggle"):
        with delay():
            datasources_altinity_edit.click_use_post_method_toggle()

    with Then("I check that url textfield is not change after clicking on the toggle"):
        with delay():
            assert datasources_altinity_edit.get_url_textfield_text() == "http://clickhouse:8123", error()


@TestStep(When)
def screenshot_panel_with_annotation(self, panel_name, annotation_name, screenshot_name):
    """Open {panel_name} panel on Annotation event_time dashboard, refresh {annotation_name} and take a screenshot."""

    with When("I go to Annotation event_time"):
        with delay():
            dashboards.open_dashboard(dashboard_name="Annotation event_time")

    try:
        with By(f"opening panel {panel_name}"):
            with delay():
                dashboard.open_panel(panel_name=panel_name)

        with By(f"refreshing {annotation_name}"):
            with delay():
                panel.refresh_annotation(annotation_name=annotation_name)

        with By(f"taking screenshot for visualization for {panel_name} panel"):
            with delay():
                panel.take_screenshot_for_visualization(screenshot_name=screenshot_name)

    finally:
        with By("discarding changes for panel"):
            with delay(after=0.5):
                panel.click_back_to_dashboard_button()

        with By("discarding changes for dashboard"):
            with delay(after=0.5):
                dashboard.discard_changes_for_dashboard()


@TestScenario
def annotations_without_time_reformatting(self):
    """Check that grafana supports annotations query in different formats."""

    # Grafana's own SQLite storage sporadically answers an annotation query with
    # "database is locked (SQLITE_BUSY)", leaving the panel without annotations;
    # retake both screenshots instead of failing on a single transient error.
    for attempt in retries(count=3, delay=5):
        with attempt:
            with When("I screenshot event_time panel"):
                screenshot_panel_with_annotation(
                    panel_name="event_time", annotation_name="annotation_1", screenshot_name="event_tme_panel"
                )

            with And("I screenshot toUInt64 panel"):
                screenshot_panel_with_annotation(
                    panel_name="toUInt64", annotation_name="annotation_2", screenshot_name="toUInt64_panel"
                )

            with Then("I compare screenshots"):
                with delay():
                    assert actions.compare_screenshots_percent(screenshot_name_1="event_tme_panel", screenshot_name_2="toUInt64_panel") > 0.9, error()


@TestScenario
def many_categories(self):
    """Check that grafana plugin supports visualizing timeseries with many categories."""

    with When("I go to ClickHouse Queries Analysis dashboard"):
        with delay():
            dashboards.open_dashboard(dashboard_name="ClickHouse Queries Analysis")

    try:
        with When("I open Queries timeline panel"):
            with delay():
                dashboard.open_panel(panel_name="Queries timeline")

        with And("I click run query button"):
            with delay():
                panel.click_run_query_button()

        with Then("I check there is no errors on the visualization"):
            with delay():
                assert panel.check_no_labels_on_visualization(labels=["normalized_query_hash", "Too many points"]), error()
    finally:
        with Finally("I discard changes for panel"):
            with delay(after=0.5):
                panel.click_back_to_dashboard_button()

        with And("I discard changes for dashboard"):
            with delay(after=0.5):
                dashboard.discard_changes_for_dashboard()


@TestScenario
def sql_expressions_issue_820(self):
    """Check that query results can be used in Grafana SQL expressions."""

    with When("I go to issue 820 dashboard"):
        with delay():
            dashboards.open_dashboard(dashboard_name="issue 820 SQL expressions")

    for panel_name, columns in [
        ("Table without a time column", ["table_service", "table_count"]),
        ("Single time series", ["single_total"]),
        ("Time series with a label column", ["label_service", "label_total"]),
        ("Time series with two value columns", ["column_name", "column_points"]),
        ("Time series from $columns", ["key_name", "key_total"]),
        ("Join of two table queries", ["join_service", "join_count", "join_countries"]),
        ("Join of a time series with a table", ["series_service", "series_total", "series_countries"]),
    ]:
        with Then(f"I check SQL expression result for panel '{panel_name}'"):
            with delay():
                assert panel.check_columns_in_table_view(columns=columns), error()


@TestScenario
def sql_expressions_browser_access_issue_820(self):
    """Check that an SQL expression over a Browser access datasource fails: expressions run on the Grafana server."""

    with When("I go to issue 820 dashboard"):
        with delay():
            dashboards.open_dashboard(dashboard_name="issue 820 SQL expressions")

    with Then("I check the notice about server-side expressions is displayed"):
        with delay():
            dashboard.wait_panel(panel_name="SQL expressions run on the Grafana server")

    with And("I check the panel with an SQL expression shows an error"):
        with delay():
            assert dashboard.check_panel_error(
                panel_name="Browser access with an SQL expression (error expected)"
            ), error()


@TestFeature
@Name("e2e")
def feature(self):
    """End-to-end tests."""

    for scenario in loads(current_module(), Scenario):
        scenario()
