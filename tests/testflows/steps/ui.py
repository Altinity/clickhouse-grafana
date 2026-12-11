import os
import json
import time
import datetime
from testflows.core import *

from selenium import webdriver as selenium_webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.remote.client_config import ClientConfig
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import NoSuchElementException, StaleElementReferenceException

# WebDriverWait ignores NoSuchElementException only, so a React re-render that
# detaches the element between find_element and the visibility/enabled check
# aborts the whole wait instead of polling again.
IGNORED_WAIT_EXCEPTIONS = (NoSuchElementException, StaleElementReferenceException)

# Caps every webdriver HTTP command so a hung browser fails in minutes, not the full 60m CI job timeout
WEBDRIVER_COMMAND_TIMEOUT = 180


@TestStep(Given)
def new_webdriver(self):
    """Create new webdriver instance."""
    self.context.driver = webdriver(
        browser=self.context.browser,
        local=self.context.local,
        local_webdriver_path=self.context.local_webdriver_path,
        global_wait_time=self.context.global_wait_time,
    )

    yield self.context.driver


@TestStep(Finally)
def append_session(self, suite_name, session_id):
    sessions_file_path = os.path.join(self.context.project_root_dir, 'tests', 'testflows', 'assets', 'sessions.json')

    if os.path.exists(sessions_file_path):
        with open(sessions_file_path, 'r') as file:
            sessions = json.load(file)
    else:
        sessions = {}

    sessions[session_id] = suite_name

    with open(sessions_file_path, 'w') as file:
        json.dump(sessions, file, indent=4)


@TestStep(Given)
def create_local_chrome_driver(
    self, browser, local_webdriver_path, common_options, is_no_sandbox, is_headless
):
    """Create a local Chrome driver instance."""

    with When("I set the local chrome options"):
        chrome_options = selenium_webdriver.ChromeOptions()

        for option in common_options:
            chrome_options.add_argument(option)

        default_download_directory = os.path.join(os.getcwd(), "download")

        chrome_options.set_capability("browserName", browser)
        chrome_options.add_experimental_option(
            "prefs",
            {
                "download.prompt_for_download": False,
                "download.directory_upgrade": True,
                "profile.default_content_settings.popups": 0,
                "download.default_directory": default_download_directory,
                "profile.default_content_setting_values.automatic_downloads": 1,
                "profile.default_content_setting_values.notifications": 2,
                "profile.default_content_setting_values.popups": 0,
            },
        )
        if is_no_sandbox:
            chrome_options.add_argument("--no-sandbox")
        if is_headless:
            chrome_options.add_argument("--headless")
            chrome_options.add_argument("window-size=2000,1200")
            chrome_options.add_argument('--enable-logging')
            chrome_options.add_argument('--v=1')

    with And("create a local webdriver instance"):
        service = Service(executable_path=local_webdriver_path)
        return selenium_webdriver.Chrome(options=chrome_options, service=service)


@TestStep(Given)
def create_remote_chrome_driver(
    self, browser, hub_url, common_options, timeout, suite=None
):
    """Create a remote Chrome driver instance."""

    with When("I set the remote chrome options"):
        remote_chrome_options = Options()

        for option in common_options:
            remote_chrome_options.add_argument(option)

        remote_chrome_prefs = {
            "credentials_enable_service": False,
            "profile.password_manager_enabled": False,
            "profile.default_content_setting_values.notifications": 2,
            "profile.default_content_setting_values.popups": 0,
        }
        remote_chrome_options.add_argument("--disable-notifications")
        remote_chrome_options.add_experimental_option("prefs", remote_chrome_prefs)
        remote_chrome_options.set_capability("browserName", browser)
        remote_chrome_options.add_experimental_option(
            "excludeSwitches", ["enable-automation"]
        )
        remote_chrome_options.add_experimental_option("useAutomationExtension", False)
        remote_chrome_options.set_capability("se:recordVideo", "true")
        remote_chrome_options.set_capability("se:screenResolution", "2000x1200")

        start_time = time.time()

    with And(f"try to create a remote webdriver instance {hub_url}"):
        client_config = ClientConfig(remote_server_addr=hub_url, timeout=WEBDRIVER_COMMAND_TIMEOUT)
        while True:
            try:
                return selenium_webdriver.Remote(
                    command_executor=hub_url, options=remote_chrome_options, client_config=client_config
                )
            except Exception:
                if time.time() - start_time >= timeout:
                    raise
                time.sleep(1)


@TestStep(Given)
def webdriver(
        self,
        browser="chrome",
        hub_url="http://localhost:4444",
        timeout=300,
        local=False,
        local_webdriver_path=None,
        is_no_sandbox=False,
        is_headless=False,
        incognito=False,
        global_wait_time=1,
        clean_up=True,
        suite="grafana"
):
    """Create a webdriver instance."""

    with Given("common options"):
        common_options = ["--disable-infobars", "start-maximized", "--disable-dev-shm-usage", "--disable-popup-blocking"]

        if incognito:
            common_options.append("--incognito")

    driver = None

    try:
        with When(f"I create a webdriver instance: local={local}"):
            if local:
                driver = create_local_chrome_driver(
                    browser=browser,
                    local_webdriver_path=local_webdriver_path,
                    common_options=common_options,
                    is_headless=is_headless,
                    is_no_sandbox=is_no_sandbox
                )
            else:
                driver = create_remote_chrome_driver(
                    browser=browser,
                    hub_url=hub_url,
                    common_options=common_options,
                    timeout=timeout,
                    suite=suite
                )

        with And("set implicit wait time"):
            driver.implicit_wait = global_wait_time
            driver.implicitly_wait(global_wait_time)

        yield driver

    finally:
        with Finally("I collect coverage info"):
            save_coverage()

        if not local:
            with Finally("append the session tags to the session.json"):
                append_session(suite_name=suite, session_id=driver.session_id)

        if clean_up and driver:
            with Finally("clean up UI.driver"):
                driver.close()
                driver.quit()


@TestStep(Given)
def create_driver(self, incognito=False, clean_up=True, suite=None):
    """Create a driver based on the arguments in the context."""

    driver = webdriver(
        browser=self.context.browser,
        local=self.context.local,
        incognito=incognito,
        clean_up=clean_up,
        suite="grafana"
    )

    return driver


@TestStep(Given)
def wait_for_element_to_be_visible(self, select_type=None, element=None, timeout=5):
    """An expectation for checking that an element is present on the DOM of a
    page and visible. Visibility means that the element is not only displayed
    but also has a height and width that is greater than 0.
    select_type - option that follows after SelectBy. (Examples: CSS, ID, XPATH, NAME)
    element - locator in string format(Example: "organizationId").
    """
    driver = self.context.driver

    wait = WebDriverWait(driver, timeout, ignored_exceptions=IGNORED_WAIT_EXCEPTIONS)
    wait.until(EC.visibility_of_element_located((select_type, element)))


@TestStep(Given)
def wait_for_element_to_be_clickable(
    self, timeout=None, poll_frequency=None, select_type=None, element=None
):
    """An Expectation for checking an element is visible and enabled such that
    you can click it.
    select_type - option that follows after SelectBy. (Examples: CSS, ID, XPATH, NAME)
    element - locator in string format(Example: "organizationId").
    """
    driver = self.context.driver
    if timeout is None:
        timeout = 5
    if poll_frequency is None:
        poll_frequency = 1

    # Dismiss any alert that might be blocking
    try:
        alert = driver.switch_to.alert
        alert.accept()
    except:
        pass

    wait = WebDriverWait(
        driver, timeout, poll_frequency, ignored_exceptions=IGNORED_WAIT_EXCEPTIONS
    )
    wait.until(EC.element_to_be_clickable((select_type, element)))


@TestStep(Given)
def wait_for_element_to_be_invisible(self, select_type=None, element=None, timeout=30):
    """An expectation for checking that an element is invisible or absent.
    select_type - option that follows after SelectBy. (Examples: CSS, ID, XPATH, NAME)
    element - locator in string format(Example: "organizationId").
    """
    driver = self.context.driver

    # implicit wait would stall every poll for an absent element, so drop it for the check
    driver.implicitly_wait(0)
    try:
        wait = WebDriverWait(
            driver, timeout, ignored_exceptions=IGNORED_WAIT_EXCEPTIONS
        )
        wait.until(EC.invisibility_of_element_located((select_type, element)))
    finally:
        driver.implicitly_wait(getattr(driver, "implicit_wait", 1))


@TestStep(Given)
def wait_for_element_to_be_present(self, select_type=None, element=None):
    """An expectation for checking that an element is present on the DOM
    of a page. This does not necessarily mean that the element is visible.
    select_type - option that follows after SelectBy. (Examples: CSS, ID, XPATH, NAME)
    element - locator in string format(Example: ".form-group>.toggle-switch").
    """
    driver = self.context.driver

    wait = WebDriverWait(driver, 5, ignored_exceptions=IGNORED_WAIT_EXCEPTIONS)
    wait.until(EC.presence_of_element_located((select_type, element)))


@TestStep(When)
def save_coverage(self):
    """Save coverage before refreshing the page."""
    driver = self.context.driver
    with By("executing 'return JSON.stringify(window.__coverage__);' in chrome console"):
        coverage_info = driver.execute_script('return JSON.stringify(window.__coverage__);')

    # Skip empty payloads and always write into tests/testflows/coverage/raw
    if coverage_info not in (None, "null"):
        with By("saving coverage into the file"):
            coverage_dir = os.path.join(current_dir(), "..", "coverage", "raw")
            os.makedirs(coverage_dir, exist_ok=True)
            timestamp = datetime.datetime.now().strftime("%Y%m%d%H%M%S%f")
            file_path = os.path.join(coverage_dir, f"coverage{timestamp}.json")
            with open(file_path, "w", encoding="utf-8") as file:
                file.write(coverage_info)

@TestStep(When)
def dismiss_alert_if_present(self):
    """Dismiss any alert that might be present."""
    driver = self.context.driver
    try:
        alert = driver.switch_to.alert
        alert.accept()
    except:
        pass


@TestStep(When)
def open_endpoint(self, endpoint):
    """Open the given endpoint."""

    with By("saving coverage"):
        save_coverage()
    with By("dismissing any alert if present before navigation"):
        dismiss_alert_if_present()
    with By("opening endpoint"):
        driver = self.context.driver
        driver.get(endpoint)
    with By("dismissing any alert if present after navigation"):
        dismiss_alert_if_present()
