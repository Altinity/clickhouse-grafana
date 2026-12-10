import time

from testflows.core import *
from testflows.asserts import error

import steps.ui as ui
from steps.delay import delay
import steps.panel.query_options.locators as query_options_locators
from steps.panel.query_options.locators import locators

from selenium.webdriver import ActionChains
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.by import By as SelectBy
from selenium.common.exceptions import StaleElementReferenceException
from selenium.webdriver.support.ui import WebDriverWait


def _retry_stale(action, attempts=5):
    """Run action, starting over when React detached an element mid-way.

    The Grafana >= 13.4 options sidebar re-renders while it opens and on every
    committed value. Every action passed here re-finds its elements and is
    idempotent, so repeating it is safe.
    """
    for attempt in range(attempts):
        try:
            return action()
        except StaleElementReferenceException:
            if attempt == attempts - 1:
                raise
            time.sleep(0.5)


def _options_sidebar_open():
    """Whether the Grafana >= 13.4 query options sidebar is open."""
    driver = current().context.driver
    return len(driver.find_elements(SelectBy.XPATH, query_options_locators.OPTIONS_SIDEBAR_XPATH)) > 0


def _open_option(option):
    """Make the input of a query option reachable.

    Up to Grafana 13.1 the inputs are already rendered once the options row is
    expanded. From 13.4 they live in a sidebar that the option's header chip
    opens, so click the chip when the input is not there yet.
    """
    driver = current().context.driver
    xpath = query_options_locators.option_input_xpath(option)
    if not driver.find_elements(SelectBy.XPATH, xpath):
        _retry_stale(lambda: locators.option_chip(option).click())
        ui.wait_for_element_to_be_visible(select_type=SelectBy.XPATH, element=xpath)


def _close_options_sidebar():
    """Close the Grafana >= 13.4 query options sidebar; a no-op on older Grafana.

    While the sidebar is open it renders the query editor inert, and its inputs
    only commit on blur, which the click on the toggle triggers.
    """
    if not _options_sidebar_open():
        return
    _retry_stale(lambda: locators.query_options_toggle.click())
    # wait for the sidebar to unmount, not just to slide out of view: while its
    # exit transition runs the inputs are still in the DOM, and the next
    # _open_option would find them and skip the chip that reopens it
    WebDriverWait(current().context.driver, 10).until(lambda driver: not _options_sidebar_open())


def _enter_option(option, value):
    """Replace the value of a query option text field and commit it."""
    _open_option(option)
    textfield = lambda: locators.option_input(option)

    def fill():
        textfield().clear()
        textfield().send_keys(Keys.CONTROL, 'a')
        textfield().send_keys(Keys.BACK_SPACE)
        textfield().send_keys(value)
        textfield().send_keys(Keys.ENTER)

    _retry_stale(fill)
    _close_options_sidebar()


@TestStep(When)
def click_query_options_dropdown(self):
    """Expand the query options row.

    From Grafana 13.4 the row is gone: the options are always shown as header
    chips, so there is nothing to expand.
    """
    driver = self.context.driver
    if driver.find_elements(SelectBy.XPATH, '//button[@aria-label="Expand query row" or @aria-label="Collapse query row"]'):
        locators.query_options_dropdown.click()
    else:
        note("no query options row to expand, options are shown as header chips")


@TestStep(When)
def enter_max_data_points(self, max_data_points):
    """Enter max data points."""

    _enter_option(query_options_locators.MAX_DATA_POINTS, max_data_points)


@TestStep(When)
def enter_min_interval(self, min_interval):
    """Enter min interval."""

    _enter_option(query_options_locators.MIN_INTERVAL, min_interval)


@TestStep(When)
def enter_relative_time(self, relative_time):
    """Enter relative time."""

    _enter_option(query_options_locators.RELATIVE_TIME, relative_time)


@TestStep(When)
def enter_time_shift(self, time_shift):
    """Enter time shift time."""

    _enter_option(query_options_locators.TIME_SHIFT, time_shift)


@TestStep(When)
def get_interval_value(self):
    """Get Interval value, from the header chip on Grafana >= 13.4."""

    driver = self.context.driver
    if driver.find_elements(SelectBy.XPATH, '//button[@aria-label="Edit Interval"]'):
        return _retry_stale(lambda: locators.interval_chip_value.text)
    return locators.interval_field.text


@TestStep(When)
def click_hide_time_info_toggle(self):
    """Click Hide time info toggle, opening the options sidebar on Grafana >= 13.4."""

    driver = self.context.driver
    if not driver.find_elements(SelectBy.XPATH, query_options_locators.HIDE_TIME_INFO_TOGGLE_XPATH):
        _retry_stale(lambda: locators.query_options_toggle.click())
        ui.wait_for_element_to_be_visible(
            select_type=SelectBy.XPATH, element=query_options_locators.HIDE_TIME_INFO_TOGGLE_XPATH
        )
    _retry_stale(lambda: locators.hide_time_info_toggle.click())
    _close_options_sidebar()


@TestStep(When)
def get_max_data_points_value(self):
    """Get Max data points value."""

    return locators.max_data_points_textfield.get_attribute('value')


@TestStep(When)
def get_min_interval_value(self):
    """Get Min interval value."""

    return locators.min_interval_textfield.get_attribute('value')


@TestStep(When)
def get_relative_time_value(self):
    """Get Relative time value."""

    return locators.relative_time_textfield.get_attribute('value')


@TestStep(When)
def get_time_shift_value(self):
    """Get Time shift value."""

    return locators.time_shift_textfield.get_attribute('value')


@TestStep(When)
def get_max_data_points_default(self):
    """Get Max data points default."""

    return locators.max_data_points_textfield.get_attribute('placeholder')


@TestStep(When)
def get_min_interval_default(self):
    """Get Min interval default."""

    return locators.min_interval_textfield.get_attribute('placeholder')


@TestStep(When)
def get_relative_time_default(self):
    """Get Relative time default."""

    return locators.relative_time_textfield.get_attribute('placeholder')


@TestStep(When)
def get_time_shift_default(self):
    """Get Time shift default."""

    return locators.time_shift_textfield.get_attribute('placeholder')


@TestStep(Then)
def check_relative_time_info_exists(self):
    """Check that relative time info exists."""
    with By(f"checking relative time info text is displayed"):
        try:
            ui.wait_for_element_to_be_present(
                select_type=SelectBy.XPATH,
                element=f'//*[@data-testid="title-items-container"]//*[contains(@class, "panel-header-item")]'
            )
            return True
        except:
            return False


@TestStep(Then)
def check_time_shift_info_exists(self):
    """Check that time shift info exists."""
    with By(f"checking shift info text is displayed"):
        try:
            ui.wait_for_element_to_be_present(
                select_type=SelectBy.XPATH,
                element=f'//*[@data-testid="title-items-container"]//*[contains(@class, "panel-header-item")]'
            )
            return True
        except:
            return False
