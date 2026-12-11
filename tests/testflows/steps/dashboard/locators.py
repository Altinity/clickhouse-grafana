from testflows.core import *
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.common.by import By as SelectBy


class Locators:
    # Locators for dashboard page

    def panel(self, panel_name):
        driver: WebDriver = current().context.driver
        return driver.find_element(SelectBy.CSS_SELECTOR, f"[data-testid='data-testid Panel header {panel_name}']")

    def menu_button_for_panel(self, panel_name):
        driver: WebDriver = current().context.driver
        return driver.find_element(SelectBy.CSS_SELECTOR, f"[data-testid='data-testid Panel menu {panel_name}']")

    def edit_button_for_panel(self):
        driver: WebDriver = current().context.driver
        return driver.find_element(SelectBy.CSS_SELECTOR, f"[data-testid='data-testid Panel menu item Edit']")



    def save_dashboard(self, grafana_version):
        driver: WebDriver = current().context.driver
        if not (grafana_version is None) and (int(grafana_version.split(".")[0]) <= 10):
            return driver.find_element(SelectBy.CSS_SELECTOR, f"[aria-label='Save dashboard']")
        else:
            return driver.find_element(SelectBy.CSS_SELECTOR, f"[data-testid='data-testid Save dashboard button']")

    def save_dashboard_title(self, grafana_version):
        driver: WebDriver = current().context.driver
        if not (grafana_version is None) and (int(grafana_version.split(".")[0]) <= 10):
            return driver.find_element(SelectBy.CSS_SELECTOR, f"[class ='css-8tk2dk-input-input']")
        else:
            # Grafana 13.2 renamed the test-id from 'Save dashboard title field' to the prefixed form
            return driver.find_element(SelectBy.CSS_SELECTOR, "[data-testid='Save dashboard title field'], [data-testid='data-testid Save dashboard title field']")

    def save_dashboard_button(self, grafana_version):
        driver: WebDriver = current().context.driver
        if not (grafana_version is None) and (int(grafana_version.split(".")[0]) <= 10):
            return driver.find_element(SelectBy.CSS_SELECTOR, f"[class ='css-td06pi-button']")
        else:
            return driver.find_element(SelectBy.CSS_SELECTOR,
                                       f"[data-testid='data-testid Save dashboard drawer button']")

    @property
    def edit_button(self):
        driver: WebDriver = current().context.driver
        return driver.find_element(SelectBy.CSS_SELECTOR, f"[data-testid='data-testid Edit dashboard button']")

    @property
    def add_button(self):
        driver: WebDriver = current().context.driver
        return driver.find_element(SelectBy.CSS_SELECTOR, f"[data-testid='data-testid Add button']")

    @property
    def add_visualization(self):
        driver: WebDriver = current().context.driver
        return driver.find_element(SelectBy.CSS_SELECTOR, f"[data-testid='data-testid Add new visualization menu item']")

    def add_buttons(self):
        """Old (<= 12.x) add button occurrences, empty list on newer Grafana."""
        driver: WebDriver = current().context.driver
        return driver.find_elements(SelectBy.CSS_SELECTOR, f"[data-testid='data-testid Add button']")

    @property
    def sidebar_new_button(self):
        """Grafana >= 13.1 dynamic dashboards: add (new) button in the edit sidebar."""
        driver: WebDriver = current().context.driver
        return driver.find_element(SelectBy.CSS_SELECTOR, f"[data-testid='data-testid Dashboard Sidebar new button']")

    @property
    def sidebar_add_new_panel(self):
        """Grafana >= 13.1 dynamic dashboards: 'Panel' card in the add sidebar."""
        driver: WebDriver = current().context.driver
        return driver.find_element(SelectBy.CSS_SELECTOR, f"[data-testid='data-testid sidebar add new panel']")

    @property
    def configure_visualization_button(self):
        """Grafana >= 13.1 dynamic dashboards: 'Configure visualization' button on a new panel."""
        driver: WebDriver = current().context.driver
        return driver.find_element(SelectBy.XPATH, "//button[.//text()='Configure visualization']")

    @property
    def dashboard_settings_button(self):
        driver: WebDriver = current().context.driver
        return driver.find_element(SelectBy.CSS_SELECTOR, f"[data-testid='data-testid Dashboard settings']")
    
    @property
    def variables_tab(self):
        driver: WebDriver = current().context.driver
        return driver.find_element(SelectBy.CSS_SELECTOR, f"[data-testid='data-testid Tab Variables']")
    
    @property
    def add_variable_button(self):
        driver: WebDriver = current().context.driver
        return driver.find_element(SelectBy.CSS_SELECTOR, f"[data-testid='data-testid Call to action button Add variable']")
    
    @property
    def variable_name_textfield(self):
        driver: WebDriver = current().context.driver
        return driver.find_element(SelectBy.CSS_SELECTOR, f"[data-testid='data-testid Variable editor Form Name field']")
    


    @property
    def go_to_query_button(self):
            driver: WebDriver = current().context.driver
            return driver.find_element(SelectBy.XPATH, f"//button[.//text()='Go to Query']")
    

    @property
    def database_dropdown(self):
        driver: WebDriver = current().context.driver
        return driver.find_element(SelectBy.XPATH, '//input[@data-testid="database-select-input"] | //*[./text()="FROM"]/..//..//input[contains(@id, "react-select")]')

    @property
    def table_dropdown(self):
        driver: WebDriver = current().context.driver
        return driver.find_element(SelectBy.XPATH, '//input[@data-testid="table-select-input"] | //*[@data-testid="table-select"]/..//input[contains(@id, "react-select")]')

    @property
    def column_timestamp_type_dropdown(self):
        driver: WebDriver = current().context.driver
        return driver.find_element(SelectBy.XPATH,
                                   '//input[@data-testid="timestamp-type-select-input"] | //*[./text()="Column timestamp type"]/..//..//input[contains(@id, "react-select")]')

    @property
    def timestamp_column_dropdown(self):
        driver: WebDriver = current().context.driver
        return driver.find_element(SelectBy.XPATH,
                                   '//input[@data-testid="timestamp-column-select-input"] | //*[./text()="Timestamp Column"]/..//..//input[contains(@id, "react-select")]')

    @property
    def date_column_dropdown(self):
        driver: WebDriver = current().context.driver
        return driver.find_element(SelectBy.XPATH,
                                   '//input[@data-testid="date-column-select-input"] | //*[./text()="Date column"]/..//..//input[contains(@id, "react-select")]')

    @property
    def show_generated_sql_button(self):
        driver: WebDriver = current().context.driver
        return driver.find_element(SelectBy.XPATH, f'//button[.//text()="Show generated SQL"]')
    
    @property
    def reformatted_query(self):
        driver: WebDriver = current().context.driver
        # Grafana >= 13.2 puts other <pre> blocks (e.g. the raw query) earlier in
        # the DOM, so anchor on the "Reformatted Query" heading instead of //pre
        return driver.find_element(
            SelectBy.XPATH,
            "//h4[normalize-space(text())='Reformatted Query']/following::pre[1]",
        )
    
    @property
    def sql_editor_input(self):
        driver: WebDriver = current().context.driver
        return driver.find_element(SelectBy.XPATH, f"//*[@class='view-lines monaco-mouse-cursor-text']")

    @property
    def input_in_sql_editor(self):
        driver: WebDriver = current().context.driver
        return driver.find_element(SelectBy.XPATH, f"//*[@class='inputarea monaco-mouse-cursor-text']")

    @property
    def values_preview(self):
        driver: WebDriver = current().context.driver
        return driver.find_element(SelectBy.XPATH, f"//*[contains(text(), 'Preview of values')]/../span")

    @property
    def query_field_for_variable(self):
        driver: WebDriver = current().context.driver
        return driver.find_element(SelectBy.CSS_SELECTOR, f"[data-testid='data-testid Variable editor Form Default Variable Query Editor textarea']")
    
    @property
    def run_variable_query_button(self):
        driver: WebDriver = current().context.driver
        # Grafana >= 13.2 variable editor modal renders the run button as the preview button
        return driver.find_element(
            SelectBy.CSS_SELECTOR,
            "[data-testid='data-testid Variable editor Run Query button'], "
            "[data-testid='data-testid Query Variable editor preview button']",
        )

    @property
    def variable_preview_options(self):
        driver: WebDriver = current().context.driver
        return driver.find_elements(
            SelectBy.CSS_SELECTOR, "[data-testid='data-testid Variable editor Preview of Values option']"
        )

    @property
    def variable_editor_apply_buttons(self):
        driver: WebDriver = current().context.driver
        return driver.find_elements(
            SelectBy.CSS_SELECTOR, "[data-testid='data-testid Query Variable editor apply button']"
        )

    @property
    def variable_editor_close_buttons(self):
        driver: WebDriver = current().context.driver
        # Grafana 13.1 modal applies changes live and only offers Close;
        # on 13.2 the same test-id is the Discard button, so use it only without Apply
        return driver.find_elements(
            SelectBy.CSS_SELECTOR, "[data-testid='data-testid Query Variable editor close button']"
        )

    @property
    def classic_add_variable_buttons(self):
        driver: WebDriver = current().context.driver
        # classic dashboard settings view (General/Variables/...), gone in Grafana >= 13.2
        return driver.find_elements(
            SelectBy.CSS_SELECTOR, "[data-testid='data-testid Call to action button Add variable']"
        )

    @property
    def dashboard_sidebar_options_button(self):
        driver: WebDriver = current().context.driver
        # Grafana >= 13.2: the dashboard sidebar has an Options tab that holds variables
        return driver.find_elements(
            SelectBy.CSS_SELECTOR, "[data-testid='data-testid Dashboard Sidebar options button']"
        )

    @property
    def sidebar_add_variable_buttons(self):
        driver: WebDriver = current().context.driver
        # Grafana >= 13.2: variables are added from the sidebar Options tab
        return driver.find_elements(
            SelectBy.CSS_SELECTOR,
            "[data-testid='data-testid add variable button'], button[aria-label='Add variable']",
        )

    @property
    def sidebar_query_variable_type_buttons(self):
        driver: WebDriver = current().context.driver
        return driver.find_elements(
            SelectBy.CSS_SELECTOR, "[data-testid='data-testid variable type query']"
        )

    @property
    def sidebar_query_variable_type_button(self):
        driver: WebDriver = current().context.driver
        return driver.find_element(SelectBy.XPATH, "//button[normalize-space(text())='Query']")

    @property
    def sidebar_open_variable_editor_button(self):
        driver: WebDriver = current().context.driver
        return driver.find_element(
            SelectBy.CSS_SELECTOR, "[data-testid='data-testid Query Variable editor open button']"
        )
    
    @property
    def apply_variable_button(self):
        driver: WebDriver = current().context.driver
        return driver.find_element(SelectBy.CSS_SELECTOR, f"[data-testid='data-testid Variable editor Apply button']")

    @property
    def variable_type_dropdown(self):
        driver: WebDriver = current().context.driver
        return driver.find_element(SelectBy.XPATH, f"//input[contains(@id, 'variable-select-input-Variable')]")

    @property
    def include_all_options_checkbox(self):
        driver: WebDriver = current().context.driver
        return driver.find_element(SelectBy.CSS_SELECTOR, f"[data-testid='data-testid Variable editor Form IncludeAll switch']")       

    @property
    def select_data_source_dropdown(self):
        driver: WebDriver = current().context.driver
        return driver.find_element(SelectBy.CSS_SELECTOR, f"[data-testid='data-testid Select a data source']")

    @property
    def time_range_dropdown(self):
        driver: WebDriver = current().context.driver
        return driver.find_element(SelectBy.CSS_SELECTOR, f"[data-testid='data-testid TimePicker Open Button']")

    @property
    def time_range_from_field(self):
        driver: WebDriver = current().context.driver
        return driver.find_element(SelectBy.CSS_SELECTOR, f"[data-testid='data-testid Time Range from field']")

    @property
    def time_range_to_field(self):
        driver: WebDriver = current().context.driver
        return driver.find_element(SelectBy.CSS_SELECTOR, f"[data-testid='data-testid Time Range to field']")

    @property
    def time_range_apply_field(self):
        driver: WebDriver = current().context.driver
        return driver.find_element(SelectBy.CSS_SELECTOR, f"[data-testid='data-testid TimePicker submit button']")

    @property
    def visualization(self):
        driver: WebDriver = current().context.driver
        return driver.find_element(SelectBy.CSS_SELECTOR, "[data-testid='data-testid panel content']")

    @property
    def green_alert_for_panel(self):
        driver: WebDriver = current().context.driver
        return driver.find_element(SelectBy.XPATH, f"//path[contains(@d,'M12')]")

    @property
    def red_alert_for_panel(self):
        driver: WebDriver = current().context.driver
        return driver.find_element(SelectBy.XPATH, f"//path[contains(@d,'M18.17')]")

    @property
    def alert_for_panel(self):
        driver: WebDriver = current().context.driver
        return driver.find_element(SelectBy.XPATH, f"//*[contains(@class,'panel-header-item')]")

    @property
    def exit_edit_button(self):
        driver: WebDriver = current().context.driver
        # Grafana 13.1 merged exit-edit into the edit button (aria-label distinguishes)
        return driver.find_element(SelectBy.CSS_SELECTOR, "[data-testid='data-testid Exit edit mode button'], [aria-label='Exit edit mode']")

    @property
    def discard_changes_confirmation_button(self):
        driver: WebDriver = current().context.driver
        return driver.find_element(SelectBy.CSS_SELECTOR, f"[data-testid='data-testid Confirm Modal Danger Button']")

locators = Locators()
