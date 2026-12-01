# Appium Java framework scaffold

Contents: 1. Layout · 2. pom.xml · 3. config · 4. DriverFactory · 5. BaseTest · 6. BaseScreen (waits + gestures) · 7. testng.xml (parallel devices) · 8. Gestures cheat sheet

Versions are known-good at time of writing; tell the user to bump to latest stable. Requires Appium 2 server with `uiautomator2` and/or `xcuitest` drivers installed.

## 1. Layout

```
src/main/java/com/example/
  config/ConfigReader.java
  driver/DriverFactory.java
  screens/BaseScreen.java
  screens/<Name>Screen.java
  components/<Name>.java
src/test/java/com/example/
  base/BaseTest.java
  tests/<feature>/<Feature>Test.java
  data/<Feature>Data.java
src/test/resources/
  config.properties
  testng-android.xml
  testng-ios.xml
apps/            (gitignored .apk/.app/.ipa)
```

## 2. pom.xml

```xml
<properties>
  <maven.compiler.source>17</maven.compiler.source>
  <maven.compiler.target>17</maven.compiler.target>
  <aspectj.version>1.9.22</aspectj.version>
</properties>
<dependencies>
  <dependency>
    <groupId>io.appium</groupId>
    <artifactId>java-client</artifactId>
    <version>9.3.0</version> <!-- brings a compatible Selenium; check Maven Central for the latest release and match it to your Appium server -->
  </dependency>
  <dependency>
    <groupId>org.testng</groupId>
    <artifactId>testng</artifactId>
    <version>7.10.2</version>
    <scope>test</scope>
  </dependency>
  <dependency>
    <groupId>io.qameta.allure</groupId>
    <artifactId>allure-testng</artifactId>
    <version>2.29.0</version>
  </dependency>
</dependencies>
<!-- surefire + aspectjweaver javaagent exactly as in a Playwright/Selenium Allure setup;
     point suiteXmlFile at ${suite} so you can run -Dsuite=src/test/resources/testng-android.xml -->
```

## 3. config.properties

```
appiumUrl=http://127.0.0.1:4723
android.app=apps/app-debug.apk
android.appPackage=com.example.app
android.appActivity=.MainActivity
ios.app=apps/MyApp.app
ios.bundleId=com.example.app
ios.platformVersion=17.5
explicitWaitSec=15
# set android.autoGrantPermissions=false (-D) for tests that verify permission dialogs
android.autoGrantPermissions=true
noReset=false
newCommandTimeoutSec=120
```

Never put an inline `# comment` after a `.properties` value: it becomes part of the value (`getBool` would then see `true   # set false...` and silently return false). Comments go on their own line.

ConfigReader: load properties from the classpath, let `-Dkey=value` override, and expose typed getters (`DriverFactory` and `BaseScreen` below use `getInt`/`getBool`):

```java
package com.example.config;

import java.io.IOException;
import java.io.InputStream;
import java.util.Properties;

public final class ConfigReader {
    private static final Properties PROPS = load();

    private ConfigReader() {}

    private static Properties load() {
        Properties p = new Properties();
        try (InputStream in = ConfigReader.class.getClassLoader().getResourceAsStream("config.properties")) {
            if (in == null) throw new IllegalStateException("config.properties not found on classpath");
            p.load(in);
        } catch (IOException e) {
            throw new IllegalStateException("Cannot read config.properties", e);
        }
        return p;
    }

    public static String get(String key) {
        String v = System.getProperty(key, PROPS.getProperty(key));
        if (v == null) throw new IllegalStateException("Missing config key: " + key);
        return v.trim();
    }

    public static int getInt(String key) { return Integer.parseInt(get(key)); }

    public static boolean getBool(String key) { return Boolean.parseBoolean(get(key)); }
}
```

## 4. DriverFactory (ThreadLocal)

```java
package com.example.driver;

import com.example.config.ConfigReader;
import io.appium.java_client.AppiumDriver;
import io.appium.java_client.android.AndroidDriver;
import io.appium.java_client.android.options.UiAutomator2Options;
import io.appium.java_client.ios.IOSDriver;
import io.appium.java_client.ios.options.XCUITestOptions;

import java.net.URI;
import java.net.URL;
import java.nio.file.Paths;
import java.time.Duration;

public final class DriverFactory {
    private static final ThreadLocal<AppiumDriver> DRIVER = new ThreadLocal<>();
    private static final ThreadLocal<String> PLATFORM = new ThreadLocal<>();

    private DriverFactory() {}

    /** platform/udid/port come from testng.xml parameters so each thread drives its own device. */
    public static AppiumDriver start(String platform, String udid, int port) {
        try {
            URL server = URI.create(ConfigReader.get("appiumUrl")).toURL();
            Duration cmdTimeout = Duration.ofSeconds(ConfigReader.getInt("newCommandTimeoutSec"));
            AppiumDriver driver;
            if ("ios".equalsIgnoreCase(platform)) {
                XCUITestOptions opts = new XCUITestOptions()
                        .setUdid(udid)
                        .setApp(Paths.get(ConfigReader.get("ios.app")).toAbsolutePath().toString())
                        .setBundleId(ConfigReader.get("ios.bundleId"))
                        .setPlatformVersion(ConfigReader.get("ios.platformVersion"))
                        .setWdaLocalPort(port)
                        .setNewCommandTimeout(cmdTimeout);
                // Real devices additionally need signing: opts.setXcodeOrgId("<team id>").setXcodeSigningId("iPhone Developer");
                // Optional: opts.setAutoAcceptAlerts(true) dismisses permission/system alerts, but hides tests that verify those alerts.
                driver = new IOSDriver(server, opts);
            } else {
                UiAutomator2Options opts = new UiAutomator2Options()
                        .setUdid(udid)
                        .setApp(Paths.get(ConfigReader.get("android.app")).toAbsolutePath().toString())
                        .setAppPackage(ConfigReader.get("android.appPackage"))
                        .setAppActivity(ConfigReader.get("android.appActivity"))
                        .setSystemPort(port)
                        .setAutoGrantPermissions(ConfigReader.getBool("android.autoGrantPermissions"))
                        .setNoReset(ConfigReader.getBool("noReset"))
                        .setNewCommandTimeout(cmdTimeout);
                driver = new AndroidDriver(server, opts);
            }
            driver.manage().timeouts().implicitlyWait(Duration.ZERO); // explicit waits only
            DRIVER.set(driver);
            PLATFORM.set(platform.toLowerCase());
            return driver;
        } catch (Exception e) {
            throw new IllegalStateException("Could not start " + platform + " session on " + udid, e);
        }
    }

    public static AppiumDriver driver() { return DRIVER.get(); }
    public static boolean isIOS() { return "ios".equals(PLATFORM.get()); }

    public static void stop() {
        try { if (DRIVER.get() != null) DRIVER.get().quit(); }
        finally { DRIVER.remove(); PLATFORM.remove(); }
    }
}
```

## 5. BaseTest

```java
package com.example.base;

import com.example.driver.DriverFactory;
import io.appium.java_client.AppiumDriver;
import io.qameta.allure.Allure;
import org.openqa.selenium.OutputType;
import org.testng.ITestResult;
import org.testng.annotations.*;

import java.io.ByteArrayInputStream;

public abstract class BaseTest {

    protected AppiumDriver driver() { return DriverFactory.driver(); }

    @Parameters({"platform", "udid", "port"})
    @BeforeMethod(alwaysRun = true)
    public void setUp(@Optional("android") String platform,
                      @Optional("emulator-5554") String udid,
                      @Optional("8200") String port) {
        DriverFactory.start(platform, udid, Integer.parseInt(port));
    }

    @AfterMethod(alwaysRun = true)
    public void tearDown(ITestResult result) {
        try {
            if (!result.isSuccess() && driver() != null) {
                Allure.addAttachment("Screenshot on failure", "image/png",
                        new ByteArrayInputStream(driver().getScreenshotAs(OutputType.BYTES)), "png");
                Allure.addAttachment("Page source on failure", "text/xml", driver().getPageSource(), "xml");
            }
        } catch (Exception e) {
            System.err.println("Failure-artifact capture failed: " + e.getMessage());
        } finally {
            DriverFactory.stop();
        }
    }
}
```

## 6. BaseScreen (waits + gestures)

```java
package com.example.screens;

import com.example.config.ConfigReader;
import com.example.driver.DriverFactory;
import io.appium.java_client.AppiumBy;
import io.appium.java_client.AppiumDriver;
import io.appium.java_client.pagefactory.AppiumFieldDecorator;
import org.openqa.selenium.Dimension;
import org.openqa.selenium.StaleElementReferenceException;
import org.openqa.selenium.TimeoutException;
import org.openqa.selenium.WebDriver;
import org.openqa.selenium.WebElement;
import org.openqa.selenium.interactions.PointerInput;
import org.openqa.selenium.interactions.Sequence;
import org.openqa.selenium.support.PageFactory;
import org.openqa.selenium.support.ui.ExpectedConditions;
import org.openqa.selenium.support.ui.WebDriverWait;

import java.time.Duration;
import java.util.List;
import java.util.Map;

public abstract class BaseScreen {
    protected final AppiumDriver driver;
    protected final WebDriverWait wait;

    protected BaseScreen(AppiumDriver driver) {
        this.driver = driver;
        this.wait = new WebDriverWait(driver, Duration.ofSeconds(ConfigReader.getInt("explicitWaitSec")));
        this.wait.ignoring(StaleElementReferenceException.class); // lists/carousels re-render on mobile
        // Zero lookup timeout in the decorator: waiting is done explicitly below.
        PageFactory.initElements(new AppiumFieldDecorator(driver, Duration.ZERO), this);
    }

    /** Each screen overrides with a reliable "screen is ready" element. */
    public abstract BaseScreen waitUntilLoaded();

    protected WebElement visible(WebElement el) { return wait.until(ExpectedConditions.visibilityOf(el)); }
    protected void tap(WebElement el) { wait.until(ExpectedConditions.elementToBeClickable(el)).click(); }
    protected void type(WebElement el, String text) { visible(el).clear(); el.sendKeys(text); }
    protected void waitGone(WebElement el) { wait.until(ExpectedConditions.invisibilityOf(el)); }
    protected String textOf(WebElement el) { return visible(el).getText(); }

    /**
     * Waits for the FULL explicitWaitSec when the element is absent, so a "not shown" check costs 15 s.
     * Use the short-timeout overload below for optional or negative checks.
     */
    public boolean isDisplayed(WebElement el) {
        try { return visible(el).isDisplayed(); } catch (Exception e) { return false; }
    }

    /** Short-timeout variant for optional UI (promo banner, rating dialog) and "should not be shown" checks. */
    public boolean isDisplayed(WebElement el, Duration timeout) {
        try {
            return new WebDriverWait(driver, timeout).until(ExpectedConditions.visibilityOf(el)).isDisplayed();
        } catch (TimeoutException e) {
            return false;
        }
    }

    /**
     * List fields (List<WebElement>) are resolved on every access and, with the zero lookup timeout
     * above, return an EMPTY list instantly if the screen is still rendering. Always go through this helper
     * for the first access to a list after navigation. The list proxy re-queries on each call, so the
     * returned list is also fresh.
     */
    protected List<WebElement> waitForElements(List<WebElement> els) { return waitForElements(els, 1); }

    protected List<WebElement> waitForElements(List<WebElement> els, int minCount) {
        wait.until((WebDriver d) -> els.size() >= minCount);
        return els;
    }

    /** Escape for a double-quoted UiSelector string. */
    private static String uiSelectorEscape(String s) { return s.replace("\\", "\\\\").replace("\"", "\\\""); }

    /** Escape for a single-quoted iOS NSPredicate string. */
    private static String predicateEscape(String s) { return s.replace("\\", "\\\\").replace("'", "\\'"); }

    /** Scroll until an element with visible text is on screen. */
    protected void scrollToText(String text) {
        if (DriverFactory.isIOS()) {
            driver.executeScript("mobile: scroll", Map.of(
                    "direction", "down", "predicateString", "label == '" + predicateEscape(text) + "'"));
        } else {
            driver.findElement(AppiumBy.androidUIAutomator(
                    "new UiScrollable(new UiSelector().scrollable(true))"
                            + ".scrollIntoView(new UiSelector().text(\"" + uiSelectorEscape(text) + "\"))"));
        }
    }

    /** Cross-platform vertical swipe using W3C actions (TouchAction is removed in java-client 9). */
    protected void swipeUp() {
        Dimension size = driver.manage().window().getSize();
        int x = size.width / 2, startY = (int) (size.height * 0.75), endY = (int) (size.height * 0.25);
        PointerInput finger = new PointerInput(PointerInput.Kind.TOUCH, "finger");
        Sequence swipe = new Sequence(finger, 1)
                .addAction(finger.createPointerMove(Duration.ZERO, PointerInput.Origin.viewport(), x, startY))
                .addAction(finger.createPointerDown(PointerInput.MouseButton.LEFT.asArg()))
                .addAction(finger.createPointerMove(Duration.ofMillis(600), PointerInput.Origin.viewport(), x, endY))
                .addAction(finger.createPointerUp(PointerInput.MouseButton.LEFT.asArg()));
        driver.perform(List.of(swipe));
    }
}
```

`ExpectedConditions.visibilityOf` on a PageFactory proxy is fine: WebDriverWait ignores `NotFoundException` while polling. Single-element fields therefore wait correctly even with `Duration.ZERO` in the decorator, but `List<WebElement>` fields do not: an empty match is not an exception, so `list.size()` / `list.get(0)` right after a navigation sees an empty or partial list. Use `waitForElements(list)` (or `waitForElements(list, n)`) for the first read, e.g. `waitForElements(productCards).get(0).click()`.

## 7. testng-android.xml (parallel devices)

`parallel="tests"` runs each `<test>` block on its own thread, and each block carries its own device parameters. For this to SPEED UP the run, the blocks must contain different tests (shards). If both blocks list the same package, every test runs once per device: that is a device-compatibility run, not parallelism, so it must be intentional and named as such.

```xml
<!DOCTYPE suite SYSTEM "https://testng.org/testng-1.0.dtd">
<suite name="Android" parallel="tests" thread-count="2">
  <!-- Sharded: each device runs a DIFFERENT half of the suite -->
  <test name="Pixel-7-shard-1">
    <parameter name="platform" value="android"/>
    <parameter name="udid" value="emulator-5554"/>
    <parameter name="port" value="8200"/>
    <classes>
      <class name="com.example.tests.login.LoginTest"/>
      <class name="com.example.tests.cart.CartTest"/>
    </classes>
  </test>
  <test name="Pixel-4-shard-2">
    <parameter name="platform" value="android"/>
    <parameter name="udid" value="emulator-5556"/>
    <parameter name="port" value="8201"/>
    <classes>
      <class name="com.example.tests.checkout.CheckoutTest"/>
      <class name="com.example.tests.profile.ProfileTest"/>
    </classes>
  </test>
</suite>
```

For a compatibility matrix (same tests on every device), keep the same `<packages>`/`<classes>` in each block and name the suite "Android-compat" so the duplication is clear.

Balanced sharding by hand drifts as tests are added. For automatic balancing, use a device pool: one `<test>` with `parallel="methods" thread-count="<number of devices>"`, and `BaseTest.setUp` borrows a free device instead of reading `udid`/`port` parameters:

```java
public final class DevicePool {
    public record Device(String udid, int port) {}

    private static final BlockingQueue<Device> FREE = new LinkedBlockingQueue<>(List.of(
            new Device("emulator-5554", 8200), new Device("emulator-5556", 8201)));   // load from config in real use
    private static final ThreadLocal<Device> HELD = new ThreadLocal<>();

    public static Device acquire() throws InterruptedException {
        Device d = FREE.poll(5, TimeUnit.MINUTES);
        if (d == null) throw new IllegalStateException("No free device within 5 minutes");
        HELD.set(d);
        return d;
    }

    public static void release() {
        Device d = HELD.get();
        if (d != null) { HELD.remove(); FREE.add(d); }
    }
}
```

`setUp` calls `DevicePool.acquire()` and passes `d.udid()`/`d.port()` to `DriverFactory.start`; `tearDown` calls `DevicePool.release()` in the `finally` after `DriverFactory.stop()`. Keep `thread-count` equal to the number of devices.

`port` is `systemPort` for Android and `wdaLocalPort` for iOS; it must be unique per parallel device.

## 8. Gestures cheat sheet

| Need | Android | iOS |
|---|---|---|
| Scroll to text | `AppiumBy.androidUIAutomator("new UiScrollable(...).scrollIntoView(new UiSelector().text(\"X\"))")` | `executeScript("mobile: scroll", Map.of("direction","down","predicateString","label == 'X'"))` |
| Swipe in element | `executeScript("mobile: swipeGesture", Map.of("elementId", ((RemoteWebElement) el).getId(), "direction","left","percent",0.75))` | `executeScript("mobile: swipe", Map.of("elementId", ((RemoteWebElement) el).getId(), "direction","left"))` |
| Long press | `executeScript("mobile: longClickGesture", Map.of("elementId", id, "duration", 1500))` | `executeScript("mobile: touchAndHold", Map.of("elementId", id, "duration", 1.5))` |
| Back | `((AndroidDriver) driver).pressKey(new KeyEvent(AndroidKey.BACK))` (imports `io.appium.java_client.android.nativekey.KeyEvent` and `io.appium.java_client.android.nativekey.AndroidKey`) | tap the nav bar back button |
| Hide keyboard | `((AndroidDriver) driver).hideKeyboard()` | tap a "Done"/return key or outside the field |
| Deep link | `driver.get("myapp://path")` or `executeScript("mobile: deepLink", Map.of("url", "...", "package", pkg))` | `executeScript("mobile: deepLink", Map.of("url","...","bundleId", id))` |
| Cross-platform swipe | W3C `PointerInput` sequence (BaseScreen.swipeUp) | same |

Note iOS `touchAndHold` duration is in seconds; Android `longClickGesture` in milliseconds.
