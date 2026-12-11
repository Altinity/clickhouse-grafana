from testflows.core import *
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.common.by import By as SelectBy


def _is_legacy(grafana_version):
    """Grafana <= 10 uses react-beautiful-dnd and data-rbd-draggable-id."""
    return (grafana_version is not None) and (int(grafana_version.split(".")[0]) <= 10)


def _row_predicate(query_name, grafana_version=None):
    """XPath predicate matching the ancestor that owns query row 'query_name'.

    Grafana 11 through 13.1 wrap the row in a react-flow-dnd element carrying
    data-rfd-draggable-id. From 13.2 the row moved out of that wrapper, which is
    still rendered but no longer contains the editor, and Grafana tags the row
    itself with data-stacked-editor-item-id instead. Grafana <= 10 uses
    react-beautiful-dnd and data-rbd-draggable-id.

    The condition has to sit on the target as an ancestor test rather than in
    front of it. A leading-anchor locator of the form //anchor//target binds to
    whichever wrapper matches and then searches inside it, so from 13.2 on it
    latches onto the rfd wrapper, finds no editor in there and gives up. Asking
    which of the target's own ancestors owns the row cannot latch onto the wrong
    wrapper.
    """
    if _is_legacy(grafana_version):
        return f"contains(@data-rbd-draggable-id, '{query_name}')"
    return (
        f"contains(@data-rfd-draggable-id, '{query_name}')"
        f" or @data-stacked-editor-item-id='{query_name}'"
    )


class Locators:
    # Locators for panel page

    def go_to_query_button(self, query_name, grafana_version=None):
        driver: WebDriver = current().context.driver
        return driver.find_element(SelectBy.XPATH, f"//button[.//text()='Go to Query'][ancestor::*[{_row_predicate(query_name, grafana_version)}]]")

    def database_dropdown(self, query_name, grafana_version=None):
        driver: WebDriver = current().context.driver
        if _is_legacy(grafana_version):
            return driver.find_element(SelectBy.XPATH, f'//*[contains(@data-rbd-draggable-id, "{query_name}")]//*[./text()="FROM"]/..//..//input[contains(@id, "react-select")]')
        # modern Grafana: the plugin renders its own data-testid on the select input
        return driver.find_element(SelectBy.XPATH, f'//input[@data-testid="database-select-input"][ancestor::*[{_row_predicate(query_name, grafana_version)}]]')

    def table_dropdown(self, query_name, grafana_version=None):
        driver: WebDriver = current().context.driver
        if _is_legacy(grafana_version):
            return driver.find_element(SelectBy.XPATH, f'//*[contains(@data-rbd-draggable-id, "{query_name}")]//*[@data-testid="table-select"]/..//input[contains(@id, "react-select")]')
        return driver.find_element(SelectBy.XPATH, f'//input[@data-testid="table-select-input"][ancestor::*[{_row_predicate(query_name, grafana_version)}]]')

    def column_timestamp_type_dropdown(self, query_name, grafana_version=None):
        driver: WebDriver = current().context.driver
        if _is_legacy(grafana_version):
            return driver.find_element(SelectBy.XPATH,
                                       f'//*[contains(@data-rbd-draggable-id, "{query_name}")]//*[./text()="Column timestamp type"]/..//..//input[contains(@id, "react-select")]')
        return driver.find_element(SelectBy.XPATH, f'//input[@data-testid="timestamp-type-select-input"][ancestor::*[{_row_predicate(query_name, grafana_version)}]]')

    def timestamp_column_dropdown(self, query_name, grafana_version=None):
        driver: WebDriver = current().context.driver
        if _is_legacy(grafana_version):
            return driver.find_element(SelectBy.XPATH,
                                       f'//*[contains(@data-rbd-draggable-id, "{query_name}")]//*[./text()="Timestamp Column"]/..//..//input[contains(@id, "react-select")]')
        return driver.find_element(SelectBy.XPATH, f'//input[@data-testid="timestamp-column-select-input"][ancestor::*[{_row_predicate(query_name, grafana_version)}]]')

    def date_column_dropdown(self, query_name, grafana_version=None):
        driver: WebDriver = current().context.driver
        if _is_legacy(grafana_version):
            return driver.find_element(SelectBy.XPATH,
                                       f'//*[contains(@data-rbd-draggable-id, "{query_name}")]//*[./text()="Date column"]/..//..//input[contains(@id, "react-select")]')
        return driver.find_element(SelectBy.XPATH, f'//input[@data-testid="date-column-select-input"][ancestor::*[{_row_predicate(query_name, grafana_version)}]]')


locators = Locators()
