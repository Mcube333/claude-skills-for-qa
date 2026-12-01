# Framework scaffold (Playwright Java + TestNG + Allure)

Contents: 1. Project layout · 2. pom.xml dependencies · 3. ConfigReader · 4. PlaywrightFactory (ThreadLocal) · 5. BaseTest · 6. BasePage · 7. testng.xml · 8. Wait patterns · 9. JUnit 5 variant notes

Versions below are known-good at time of writing; tell the user to bump to the latest stable.

## 1. Project layout

```
src/
  main/java/com/example/
    config/ConfigReader.java
    factory/PlaywrightFactory.java
    pages/BasePage.java
    pages/<Feature>Page.java
    components/<Component>.java
  test/java/com/example/
    base/BaseTest.java
    tests/<feature>/<Feature>Test.java
    data/<Feature>Data.java
  test/resources/
    config.properties
    testng.xml
    allure.properties
```

## 2. pom.xml dependencies

```xml
<properties>
  <maven.compiler.source>17</maven.compiler.source>
  <maven.compiler.target>17</maven.compiler.target>
  <aspectj.version>1.9.22</aspectj.version>
  <allure.version>2.29.0</allure.version>
</properties>

<dependencies>
  <dependency>
    <groupId>com.microsoft.playwright</groupId>
    <artifactId>playwright</artifactId>
    <version>1.49.0</version>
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
    <version>${allure.version}</version>
  </dependency>
</dependencies>

<build>
  <plugins>
    <plugin>
      <groupId>org.apache.maven.plugins</groupId>
      <artifactId>maven-surefire-plugin</artifactId>
      <version>3.2.5</version>
      <configuration>
        <suiteXmlFiles>
          <suiteXmlFile>src/test/resources/testng.xml</suiteXmlFile>
        </suiteXmlFiles>
        <argLine>
          -javaagent:"${settings.localRepository}/org/aspectj/aspectjweaver/${aspectj.version}/aspectjweaver-${aspectj.version}.jar"
        </argLine>
      </configuration>
      <dependencies>
        <dependency>
          <groupId>org.aspectj</groupId>
          <artifactId>aspectjweaver</artifactId>
          <version>${aspectj.version}</version>
        </dependency>
      </dependencies>
    </plugin>
  </plugins>
</build>
```

The AspectJ agent is what makes `@Step` on page methods show up in Allure.

Browsers: `Playwright.create()` downloads the browser binaries on first use, which is slow and flaky on fresh CI agents. Install them as an explicit setup step (cacheable), before running tests:

```
mvn exec:java -e -D exec.mainClass=com.microsoft.playwright.CLI -D exec.args="install --with-deps chromium"
```

`--with-deps` also installs OS libraries on Linux; drop it on Windows/macOS and list `firefox webkit` as needed. The CLI is part of the `playwright` dependency, so no extra plugin is required for this command (run it from the project directory, once the dependency is resolvable).

## 3. ConfigReader

```java
package com.example.config;

import java.io.InputStream;
import java.util.Properties;

public final class ConfigReader {
    private static final Properties PROPS = new Properties();

    static {
        try (InputStream in = ConfigReader.class.getClassLoader()
                .getResourceAsStream("config.properties")) {
            if (in == null) throw new IllegalStateException("config.properties not found");
            PROPS.load(in);
        } catch (Exception e) {
            throw new ExceptionInInitializerError(e);
        }
    }

    private ConfigReader() {}

    /** System property (-Dkey=value) wins over the file, so CI can override. */
    public static String get(String key) {
        return System.getProperty(key, PROPS.getProperty(key));
    }

    public static int getInt(String key) { return Integer.parseInt(get(key)); }
    public static boolean getBool(String key) { return Boolean.parseBoolean(get(key)); }
}
```

`config.properties`:
```
baseUrl=https://www.saucedemo.com
browser=chromium
headless=true
defaultTimeoutMs=10000
navigationTimeoutMs=30000
longTimeoutMs=30000
testIdAttribute=data-test
traceOnFailure=true
```

`longTimeoutMs` is for the few known-slow operations (report generation, payment redirect); pass it as an explicit per-assertion timeout (section 8) rather than raising the global default.

`allure.properties` (in `src/test/resources`):
```
allure.results.directory=target/allure-results
allure.link.tms.pattern=https://your-tms.example.com/case/{}
allure.link.issue.pattern=https://your-tracker.example.com/browse/{}
```

The two `allure.link.*` lines turn `@TmsLink("TC-012")` / `@Issue("BUG-7")` into clickable links; replace the URLs with the team's tracker or delete the lines. Generate the report with `allure serve target/allure-results`.

## 4. PlaywrightFactory (ThreadLocal sessions)

Lifecycle: one `Playwright` and one `Browser` per worker thread, created lazily on the thread's first test and reused by every later test on that thread; a fresh `BrowserContext` + `Page` per test. Launching a browser per test costs seconds each; a new context is milliseconds and gives full isolation (cookies, storage, cache). Because TestNG threads are pooled and have no per-thread teardown hook, every created `Playwright` is also recorded in a concurrent set and closed once in `@AfterSuite`.

```java
package com.example.factory;

import com.example.config.ConfigReader;
import com.microsoft.playwright.*;

import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;

public final class PlaywrightFactory {

    private static final ThreadLocal<Playwright> PLAYWRIGHT = new ThreadLocal<>();
    private static final ThreadLocal<Browser> BROWSER = new ThreadLocal<>();
    private static final ThreadLocal<BrowserContext> CONTEXT = new ThreadLocal<>();
    private static final ThreadLocal<Page> PAGE = new ThreadLocal<>();

    /** Every Playwright ever created, so the suite-level hook can close them (thread-pool threads never "end"). */
    private static final Set<Playwright> ALL = ConcurrentHashMap.newKeySet();

    private PlaywrightFactory() {}

    /** Per-test: new context + page on this thread's (reused) browser. */
    public static Page start() {
        Browser browser = browser();

        BrowserContext ctx = browser.newContext(new Browser.NewContextOptions()
                .setBaseURL(ConfigReader.get("baseUrl"))
                .setViewportSize(1440, 900));
        ctx.setDefaultTimeout(ConfigReader.getInt("defaultTimeoutMs"));
        ctx.setDefaultNavigationTimeout(ConfigReader.getInt("navigationTimeoutMs"));
        if (ConfigReader.getBool("traceOnFailure")) {
            ctx.tracing().start(new Tracing.StartOptions()
                    .setScreenshots(true).setSnapshots(true).setSources(true));
        }
        CONTEXT.set(ctx);

        Page page = ctx.newPage();
        PAGE.set(page);
        return page;
    }

    /** Lazily creates this thread's Playwright + Browser; relaunches if the browser died. */
    private static Browser browser() {
        Browser browser = BROWSER.get();
        if (browser != null && browser.isConnected()) return browser;

        Playwright pw = PLAYWRIGHT.get();
        if (pw == null) {
            pw = Playwright.create();
            pw.selectors().setTestIdAttribute(ConfigReader.get("testIdAttribute"));
            PLAYWRIGHT.set(pw);
            ALL.add(pw);
        }
        BrowserType.LaunchOptions launch = new BrowserType.LaunchOptions()
                .setHeadless(ConfigReader.getBool("headless"));
        browser = switch (ConfigReader.get("browser")) {
            case "firefox" -> pw.firefox().launch(launch);
            case "webkit"  -> pw.webkit().launch(launch);
            default        -> pw.chromium().launch(launch);
        };
        BROWSER.set(browser);
        return browser;
    }

    public static Page page() { return PAGE.get(); }
    public static BrowserContext context() { return CONTEXT.get(); }

    /** Per-test teardown: closes only the context (and its page). Browser and Playwright stay for the next test. */
    public static void stop() {
        try { if (CONTEXT.get() != null) CONTEXT.get().close(); } finally { CONTEXT.remove(); PAGE.remove(); }
    }

    /** Once per suite (@AfterSuite): closes every thread's Playwright, which also closes its browsers. */
    public static void shutdownAll() {
        for (Playwright pw : ALL) {
            try { pw.close(); } catch (Exception e) { System.err.println("Playwright close failed: " + e.getMessage()); }
        }
        ALL.clear();
    }
}
```

One `Playwright` + `Browser` per thread is deliberate: the Playwright Java objects are not thread-safe, so they are never shared across threads, but they are reused across the tests of one thread. Isolation comes from the per-test `BrowserContext`.

## 5. BaseTest

```java
package com.example.base;

import com.example.config.ConfigReader;
import com.example.factory.PlaywrightFactory;
import com.microsoft.playwright.Page;
import com.microsoft.playwright.Tracing;
import io.qameta.allure.Allure;
import org.testng.ITestResult;
import org.testng.annotations.AfterMethod;
import org.testng.annotations.AfterSuite;
import org.testng.annotations.BeforeMethod;

import java.io.ByteArrayInputStream;
import java.io.InputStream;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.util.UUID;

public abstract class BaseTest {

    protected Page page() { return PlaywrightFactory.page(); }

    @BeforeMethod(alwaysRun = true)
    public void setUp() {
        PlaywrightFactory.start();
    }

    @AfterMethod(alwaysRun = true)
    public void tearDown(ITestResult result) {
        boolean failed = !result.isSuccess();
        // Separate try blocks: a failed screenshot must not skip stopping the trace (and vice versa).
        if (failed && page() != null) {
            try {
                Allure.addAttachment("Screenshot on failure", "image/png",
                        new ByteArrayInputStream(page().screenshot(new Page.ScreenshotOptions().setFullPage(true))),
                        "png");
                Allure.addAttachment("URL on failure", page().url());
            } catch (Exception e) {
                System.err.println("Screenshot capture failed: " + e.getMessage());
            }
        }
        try {
            stopTracing(result, failed);
        } catch (Exception e) {
            System.err.println("Trace capture failed: " + e.getMessage());
        } finally {
            PlaywrightFactory.stop();
        }
    }

    private void stopTracing(ITestResult result, boolean failed) throws Exception {
        if (!ConfigReader.getBool("traceOnFailure") || PlaywrightFactory.context() == null) return;
        if (!failed) {
            PlaywrightFactory.context().tracing().stop();      // discard the trace for passing tests
            return;
        }
        Files.createDirectories(Paths.get("target/traces"));
        // UUID keeps names unique across parallel tests and data-provider rows without thread-id APIs
        // (Thread#getId is deprecated since Java 19; Thread#threadId needs Java 19+).
        Path trace = Paths.get("target/traces",
                result.getMethod().getMethodName() + "-" + UUID.randomUUID().toString().substring(0, 8) + ".zip");
        PlaywrightFactory.context().tracing().stop(new Tracing.StopOptions().setPath(trace));
        try (InputStream in = Files.newInputStream(trace)) {   // closed after Allure has copied it
            Allure.addAttachment("Playwright trace (open with: npx playwright show-trace)",
                    "application/zip", in, "zip");
        }
    }

    /** Once per suite: closes every worker thread's Playwright/Browser (see PlaywrightFactory). */
    @AfterSuite(alwaysRun = true)
    public void shutdownPlaywright() {
        PlaywrightFactory.shutdownAll();
    }
}
```

## 6. BasePage

```java
package com.example.pages;

import com.microsoft.playwright.Locator;
import com.microsoft.playwright.Page;
import com.microsoft.playwright.Response;

import java.util.function.Predicate;

import static com.microsoft.playwright.assertions.PlaywrightAssertions.assertThat;

public abstract class BasePage {
    protected final Page page;

    protected BasePage(Page page) {
        this.page = page;
    }

    /** Run an action and wait for the matching network response, instead of sleeping. */
    protected Response clickAndWaitForResponse(Locator target, Predicate<Response> matcher) {
        return page.waitForResponse(matcher, target::click);
    }

    protected void waitUntilHidden(Locator loader) {
        assertThat(loader).isHidden();
    }

    /** Pages override this with a stable "page is ready" signal. */
    public abstract BasePage waitUntilLoaded();
}
```

## 7. testng.xml (parallel)

```xml
<!DOCTYPE suite SYSTEM "https://testng.org/testng-1.0.dtd">
<suite name="Regression" parallel="methods" thread-count="4">
  <test name="Web">
    <packages>
      <package name="com.example.tests.*"/>
    </packages>
  </test>
</suite>
```

`parallel="methods"` only works because every Playwright object is ThreadLocal: each worker thread owns its own Playwright + Browser (reused across its tests) and every test gets a fresh `BrowserContext`/`Page`. Tests must never touch another thread's objects.

## 8. Wait patterns

| Situation | Use | Avoid |
|---|---|---|
| Element should appear | `assertThat(loc).isVisible()` | `Thread.sleep`, `waitForTimeout` (both banned everywhere in tests and page objects, no exceptions) |
| Text updates async (price, count) | `assertThat(loc).hasText("$1,299")` / `containsText` | reading `textContent()` then asserting |
| List loads | `assertThat(items).hasCount(6)` | `items.count()` immediately |
| Action triggers API | `page.waitForResponse(r -> r.url().contains("/api/cart") && r.ok(), () -> btn.click())` | clicking then sleeping |
| Spinner | `assertThat(spinner).isHidden()` | polling loops |
| Navigation | `page.waitForURL("**/checkout-step-one.html")` or `assertThat(page).hasURL(...)` | checking `page.url()` right after click |
| Element must exist but may be offscreen | `loc.waitFor(new Locator.WaitForOptions().setState(WaitForSelectorState.ATTACHED))` | |
| Custom polling, page state | `page.waitForFunction("() => window.appReady === true")` | `waitForTimeout`, ad-hoc sleeps |
| Custom polling, non-UI condition (API, DB, file) | a bounded retry with a deadline from config, e.g. Awaitility `await().atMost(Duration.ofMillis(ConfigReader.getInt("longTimeoutMs"))).until(...)` (add `org.awaitility:awaitility` as a test dependency) | `Thread.sleep` loops |

Imports: `import static com.microsoft.playwright.assertions.PlaywrightAssertions.assertThat;`, `com.microsoft.playwright.options.WaitForSelectorState`, `com.microsoft.playwright.options.AriaRole`.

Custom assertion timeout: `assertThat(loc).isVisible(new LocatorAssertions.IsVisibleOptions().setTimeout(ConfigReader.getInt("longTimeoutMs")))`.

## 9. JUnit 5 variant notes

If the user's project uses JUnit 5: replace `@BeforeMethod/@AfterMethod` with `@BeforeEach/@AfterEach`, use `allure-junit5`, detect failure via a `TestWatcher` extension (or `AfterTestExecutionCallback`) instead of `ITestResult`, `@DataProvider` → `@ParameterizedTest` + `@MethodSource`, and enable parallelism in `junit-platform.properties` (`junit.jupiter.execution.parallel.enabled=true`, `mode.default=concurrent`). ThreadLocal design is unchanged.
