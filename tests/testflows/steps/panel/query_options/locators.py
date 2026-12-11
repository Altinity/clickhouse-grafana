from testflows.core import *
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.common.by import By as SelectBy


# Query option fields as (label, legacy input id). Up to Grafana 13.1 the
# options sit in a collapsible row as inputs with these ids. From 13.4 the row
# header shows one "Edit <label>" chip per option, and the inputs live in a
# sidebar that the chips open, carrying only aria-label=<label>.
MAX_DATA_POINTS = ("Max data points", "max-data-points-input")
MIN_INTERVAL = ("Min interval", "min-interval-input")
RELATIVE_TIME = ("Relative time", "relative-time-input")
TIME_SHIFT = ("Time shift", "time-shift-input")


def option_input_xpath(option):
    """XPath for the input of a query option, either generation."""
    label, legacy_id = option
    return f'//input[@id="{legacy_id}" or @aria-label="{label}"]'


# Present only while the Grafana >= 13.4 options sidebar is open: a sidebar
# input has the aria-label but not the legacy id.
OPTIONS_SIDEBAR_XPATH = '//input[@aria-label="Max data points" and not(@id="max-data-points-input")]'

HIDE_TIME_INFO_TOGGLE_XPATH = (
    '//input[@id="hide-time-info-switch" or (@role="switch" and @aria-label="Hide time info")]'
    '/following-sibling::label[1]'
)


class Locators:
    # Locators for panel page

    @property
    def query_options_dropdown(self):
        """Expand button of the legacy query options row; absent from Grafana 13.4."""
        driver: WebDriver = current().context.driver
        return driver.find_element(SelectBy.XPATH, f'//button[@aria-label="Expand query row" or @aria-label="Collapse query row"]')

    @property
    def query_options_toggle(self):
        """Grafana >= 13.4 button that opens and closes the query options sidebar."""
        driver: WebDriver = current().context.driver
        return driver.find_element(SelectBy.XPATH, '//button[@aria-label="Query options"]')

    def option_chip(self, option):
        """Grafana >= 13.4 header chip that opens the sidebar focused on the option."""
        driver: WebDriver = current().context.driver
        return driver.find_element(SelectBy.XPATH, f'//button[@aria-label="Edit {option[0]}"]')

    def option_input(self, option):
        driver: WebDriver = current().context.driver
        return driver.find_element(SelectBy.XPATH, option_input_xpath(option))

    @property
    def max_data_points_textfield(self):
        return self.option_input(MAX_DATA_POINTS)

    @property
    def interval_field(self):
        driver: WebDriver = current().context.driver
        return driver.find_element(SelectBy.XPATH,
                                   "//label[contains(., 'Interval')]/following-sibling::span[1]")

    @property
    def interval_chip_value(self):
        """Grafana >= 13.4 Interval chip; its last span holds the computed interval."""
        driver: WebDriver = current().context.driver
        return driver.find_element(SelectBy.XPATH, '(//button[@aria-label="Edit Interval"]//span)[last()]')

    @property
    def min_interval_textfield(self):
        return self.option_input(MIN_INTERVAL)

    @property
    def relative_time_textfield(self):
        return self.option_input(RELATIVE_TIME)

    @property
    def time_shift_textfield(self):
        return self.option_input(TIME_SHIFT)

    @property
    def hide_time_info_toggle(self):
        driver: WebDriver = current().context.driver
        return driver.find_element(SelectBy.XPATH, HIDE_TIME_INFO_TOGGLE_XPATH)

    @property
    def relative_time_info(self):
        driver: WebDriver = current().context.driver
        return driver.find_element(SelectBy.XPATH,
                                   f'//*[@data-testid="title-items-container"]//*[contains(@class, "panel-header-item")]')

    @property
    def timeshift_info(self):
        driver: WebDriver = current().context.driver
        return driver.find_element(SelectBy.XPATH,
                                   f'//*[@data-testid="title-items-container"]//*[contains(@class, "panel-header-item")]')


locators = Locators()
