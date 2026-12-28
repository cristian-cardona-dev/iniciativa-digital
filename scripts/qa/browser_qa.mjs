#!/usr/bin/env node
/**
 * QA de navegador real (Issue #80) sobre el artefacto construido de Pages.
 *
 * - Sirve el directorio `_site` en 127.0.0.1 con un servidor estatico local,
 *   o usa `--url` para QA publica post-deploy.
 * - Descubre todas las paginas HTML del artefacto (o usa --page en modo URL).
 * - Playwright Chromium en escritorio (1440x900) y movil (390x844).
 * - Comprueba render, consola sin errores, red sin 4xx/5xx propios (y sin
 *   fallos de peticiones propias) y axe-core sin violaciones critical/serious.
 * - Guarda informe JSON, resumen Markdown y capturas en el report-dir.
 *
 * Uso:
 *   node scripts/qa/browser_qa.mjs --dist _site --report-dir qa-report/browser
 *   node scripts/qa/browser_qa.mjs --url https://.../iniciativa-digital/ \
 *     --page index.html --page privacidad.html \
 *     --report-dir qa-report/public --label public --expected-sha <sha>
 */
import { createServer } from "node:http";
import {
  appendFileSync,
  createReadStream,
  existsSync,
  mkdirSync,
  readdirSync,
  statSync,
  writeFileSync,
} from "node:fs";
import { createRequire } from "node:module";
import { dirname, extname, join, normalize, relative, resolve, sep } from "node:path";
import { fileURLToPath } from "node:url";
import { chromium } from "playwright";

const __dirname = dirname(fileURLToPath(import.meta.url));
const ROOT = resolve(__dirname, "..", "..");
const require = createRequire(import.meta.url);
const AXE_PATH = require.resolve("axe-core/axe.min.js");

const CONTENT_TYPES = {
  ".html": "text/html; charset=utf-8",
  ".htm": "text/html; charset=utf-8",
  ".css": "text/css; charset=utf-8",
  ".js": "text/javascript; charset=utf-8",
  ".mjs": "text/javascript; charset=utf-8",
  ".json": "application/json; charset=utf-8",
  ".svg": "image/svg+xml",
  ".png": "image/png",
  ".jpg": "image/jpeg",
  ".jpeg": "image/jpeg",
  ".webp": "image/webp",
  ".avif": "image/avif",
  ".ico": "image/x-icon",
  ".txt": "text/plain; charset=utf-8",
  ".xml": "application/xml; charset=utf-8",
};

const VIEWPORTS = [
  {
    name: "desktop",
    contextOptions: { viewport: { width: 1440, height: 900 }, deviceScaleFactor: 1 },
  },
  {
    name: "mobile",
    contextOptions: {
      viewport: { width: 390, height: 844 },
      deviceScaleFactor: 2,
      isMobile: true,
      hasTouch: true,
    },
  },
];

function slugify(value) {
  return value
    .replace(/^\/+|\/+$/g, "")
    .replace(/\.[a-z0-9]+$/i, "")
    .replace(/[^a-z0-9]+/gi, "-")
    .replace(/^-+|-+$/g, "") || "index";
}

function parseArgs(argv) {
  const args = {
    dist: null,
    url: null,
    reportDir: "qa-report/browser",
    expectedSha: process.env.GITHUB_SHA || null,
    label: null,
    pages: [],
  };
  for (let i = 0; i < argv.length; i += 1) {
    const arg = argv[i];
    if (arg === "--dist") args.dist = argv[++i];
    else if (arg === "--url") args.url = argv[++i];
    else if (arg === "--report-dir") args.reportDir = argv[++i];
    else if (arg === "--expected-sha") args.expectedSha = argv[++i];
    else if (arg === "--label") args.label = argv[++i];
    else if (arg === "--page") args.pages.push(argv[++i]);
    else if (arg === "--help") {
      console.log(
        "Uso: node scripts/qa/browser_qa.mjs (--dist <dir> | --url <url>) " +
          "[--page <archivo.html>]... [--report-dir <dir>] " +
          "[--expected-sha <sha>] [--label <name>]",
      );
      process.exit(0);
    } else {
      throw new Error(`Argumento no reconocido: ${arg}`);
    }
  }
  if ((args.dist && args.url) || (!args.dist && !args.url)) {
    throw new Error("Debes indicar exactamente uno de --dist o --url");
  }
  if (!args.label) args.label = args.dist ? "artifact" : "public";
  return args;
}

function discoverHtmlPages(distDir) {
  const root = resolve(distDir);
  if (!existsSync(root) || !statSync(root).isDirectory()) {
    throw new Error(`No existe el directorio del artefacto: ${root}`);
  }
  const pages = [];
  const visit = (dir) => {
    for (const entry of readdirSync(dir, { withFileTypes: true })) {
      const full = join(dir, entry.name);
      if (entry.isDirectory()) visit(full);
      else if (entry.isFile() && /\.html?$/i.test(entry.name)) {
        pages.push(relative(root, full).split(sep).join("/"));
      }
    }
  };
  visit(root);
  pages.sort((a, b) => {
    if (a === "index.html") return -1;
    if (b === "index.html") return 1;
    return a.localeCompare(b);
  });
  if (!pages.length) throw new Error(`No se encontraron paginas HTML en ${root}`);
  return pages;
}

function startStaticServer(distDir) {
  const root = resolve(distDir);
  if (!existsSync(root) || !statSync(root).isDirectory()) {
    throw new Error(`No existe el directorio del artefacto: ${root}`);
  }
  const server = createServer((req, res) => {
    try {
      const requestUrl = new URL(req.url || "/", "http://127.0.0.1");
      let pathname = decodeURIComponent(requestUrl.pathname);
      if (pathname.endsWith("/")) pathname += "index.html";
      const candidate = normalize(join(root, pathname));
      if (candidate !== root && !candidate.startsWith(root + sep)) {
        res.writeHead(403, { "content-type": "text/plain; charset=utf-8" });
        res.end("forbidden");
        return;
      }
      let filePath = candidate;
      if (existsSync(filePath) && statSync(filePath).isDirectory()) {
        filePath = join(filePath, "index.html");
      }
      if (!existsSync(filePath) || !statSync(filePath).isFile()) {
        res.writeHead(404, { "content-type": "text/plain; charset=utf-8" });
        res.end("not found");
        return;
      }
      res.writeHead(200, {
        "content-type":
          CONTENT_TYPES[extname(filePath).toLowerCase()] || "application/octet-stream",
        "cache-control": "no-store",
      });
      createReadStream(filePath).pipe(res);
    } catch (error) {
      res.writeHead(500, { "content-type": "text/plain; charset=utf-8" });
      res.end(`error: ${error.message}`);
    }
  });
  return new Promise((resolvePromise, reject) => {
    server.once("error", reject);
    server.listen(0, "127.0.0.1", () => {
      const { port } = server.address();
      resolvePromise({ server, url: `http://127.0.0.1:${port}/` });
    });
  });
}

function pageUrl(baseUrl, pageRel) {
  if (pageRel === "index.html" || pageRel === "./index.html") return baseUrl;
  return new URL(pageRel, baseUrl).href;
}

function isOwnUrl(url, ownOrigin, ownBasePath) {
  try {
    const parsed = new URL(url);
    if (parsed.origin !== ownOrigin) return false;
    if (!ownBasePath || ownBasePath === "/") return true;
    return parsed.pathname.startsWith(ownBasePath);
  } catch {
    return false;
  }
}

async function scrollThroughPage(page) {
  await page.evaluate(async () => {
    const wait = (ms) => new Promise((resolve) => setTimeout(resolve, ms));
    const step = Math.max(240, Math.floor(window.innerHeight * 0.75));
    const height = Math.max(
      document.body.scrollHeight,
      document.documentElement.scrollHeight,
    );
    for (let y = 0; y <= height; y += step) {
      window.scrollTo(0, y);
      await wait(40);
    }
    window.scrollTo(0, 0);
    await wait(80);
  });
  await page.waitForLoadState("networkidle", { timeout: 8000 }).catch(() => {});
  await page
    .evaluate(async () => {
      if (document.fonts && document.fonts.ready) {
        await Promise.race([
          document.fonts.ready,
          new Promise((resolve) => setTimeout(resolve, 5000)),
        ]);
      }
      await Promise.all(
        Array.from(document.images).map((img) => {
          if (img.complete) return Promise.resolve();
          return new Promise((resolve) => {
            const done = () => resolve();
            img.addEventListener("load", done, { once: true });
            img.addEventListener("error", done, { once: true });
            setTimeout(done, 5000);
          });
        }),
      );
    })
    .catch(() => {});
}

async function inspectViewport(browser, viewport, targetUrl, reportDir, pageId) {
  const own = new URL(targetUrl);
  const ownOrigin = own.origin;
  const ownBasePath = own.pathname.endsWith("/") ? own.pathname : `${own.pathname}/`;
  const context = await browser.newContext(viewport.contextOptions);
  const page = await context.newPage();
  const consoleErrors = [];
  const pageErrors = [];
  const ownHttpErrors = [];
  const externalHttpErrors = [];
  const ownRequestFailures = [];
  const externalRequestFailures = [];
  const prefix = `${pageId}:${viewport.name}`;

  page.on("console", (msg) => {
    if (msg.type() !== "error") return;
    const location = msg.location();
    consoleErrors.push({
      text: msg.text(),
      url: location.url || null,
      line: location.lineNumber ?? null,
      column: location.columnNumber ?? null,
      own: !location.url || isOwnUrl(location.url, ownOrigin, ownBasePath),
    });
  });
  page.on("pageerror", (error) => {
    pageErrors.push({ message: error.message, stack: error.stack || null });
  });
  page.on("response", (response) => {
    const status = response.status();
    if (status < 400) return;
    const url = response.url();
    const item = { url, status, statusText: response.statusText() };
    if (isOwnUrl(url, ownOrigin, ownBasePath)) ownHttpErrors.push(item);
    else externalHttpErrors.push(item);
  });
  page.on("requestfailed", (request) => {
    const url = request.url();
    const item = {
      url,
      method: request.method(),
      failure: request.failure()?.errorText || "unknown",
    };
    if (isOwnUrl(url, ownOrigin, ownBasePath)) ownRequestFailures.push(item);
    else externalRequestFailures.push(item);
  });

  const failures = [];
  let render = null;
  let axeSummary = null;
  let screenshot = null;

  try {
    const response = await page.goto(targetUrl, {
      waitUntil: "load",
      timeout: 45000,
    });
    if (!response) {
      failures.push(`${prefix}: la navegacion no devolvio respuesta`);
    } else if (response.status() >= 400) {
      failures.push(`${prefix}: la pagina principal devolvio HTTP ${response.status()}`);
    }
    await page.waitForTimeout(300);
    await scrollThroughPage(page);

    render = await page.evaluate(() => {
      const box = (element) => {
        if (!element) return null;
        const rect = element.getBoundingClientRect();
        const style = window.getComputedStyle(element);
        const visible =
          style.display !== "none" &&
          style.visibility !== "hidden" &&
          Number(style.opacity) > 0 &&
          rect.width > 0 &&
          rect.height > 0;
        return {
          text: (element.innerText || "").trim().slice(0, 200),
          width: Math.round(rect.width),
          height: Math.round(rect.height),
          visible,
        };
      };
      return {
        title: document.title,
        bodyTextLength: (document.body.innerText || "").trim().length,
        h1: box(document.querySelector("h1")),
        main: box(document.querySelector("main")),
        scrollWidth: document.documentElement.scrollWidth,
        clientWidth: document.documentElement.clientWidth,
        images: Array.from(document.images).map((img) => ({
          src: img.getAttribute("src"),
          alt: img.getAttribute("alt"),
          complete: img.complete,
          naturalWidth: img.naturalWidth,
          naturalHeight: img.naturalHeight,
        })),
      };
    });

    if (!render.title || render.title.trim().length < 5) {
      failures.push(`${prefix}: render sin titulo de documento`);
    }
    if (render.bodyTextLength < 100) {
      failures.push(
        `${prefix}: render con contenido visible insuficiente (${render.bodyTextLength} chars)`,
      );
    }
    if (!render.h1 || !render.h1.visible) {
      failures.push(`${prefix}: render sin h1 visible`);
    }
    if (!render.main || !render.main.visible) {
      failures.push(`${prefix}: render sin landmark main visible`);
    }
    if (render.scrollWidth > render.clientWidth + 1) {
      failures.push(
        `${prefix}: desbordamiento horizontal (${render.scrollWidth}px > ${render.clientWidth}px)`,
      );
    }
    for (const img of render.images) {
      if (img.src && (!img.complete || img.naturalWidth === 0)) {
        failures.push(`${prefix}: imagen no renderizada: ${img.src}`);
      }
    }

    await page.addScriptTag({ path: AXE_PATH });
    const axeResults = await page.evaluate(async () => {
      if (!window.axe) throw new Error("axe-core no se inyecto en la pagina");
      const result = await window.axe.run(document, {
        resultTypes: ["violations"],
      });
      return {
        violations: result.violations.map((violation) => ({
          id: violation.id,
          impact: violation.impact,
          help: violation.help,
          helpUrl: violation.helpUrl,
          tags: violation.tags,
          nodes: violation.nodes.map((node) => ({
            target: node.target,
            html: node.html,
            failureSummary: node.failureSummary || null,
          })),
        })),
        passes: result.passes.length,
        incomplete: result.incomplete.length,
      };
    });
    const byImpact = {};
    for (const violation of axeResults.violations) {
      const impact = violation.impact || "unknown";
      byImpact[impact] = (byImpact[impact] || 0) + 1;
      if (impact === "critical" || impact === "serious") {
        failures.push(
          `${prefix}: axe ${impact} ${violation.id} (${violation.nodes.length} nodos): ${violation.help}`,
        );
      }
    }
    axeSummary = {
      violations: axeResults.violations,
      counts: {
        total: axeResults.violations.length,
        critical: byImpact.critical || 0,
        serious: byImpact.serious || 0,
        moderate: byImpact.moderate || 0,
        minor: byImpact.minor || 0,
      },
      passes: axeResults.passes,
      incomplete: axeResults.incomplete,
    };

    const screenshotName = `${pageId}-${viewport.name}.png`;
    const screenshotPath = join(reportDir, "screenshots", screenshotName);
    await page.screenshot({ path: screenshotPath, fullPage: true });
    screenshot = `screenshots/${screenshotName}`;
  } catch (error) {
    failures.push(`${prefix}: excepcion de QA: ${error.message}`);
  }

  for (const error of consoleErrors) {
    failures.push(
      `${prefix}: console error: ${error.text} (${error.url || "inline"})`,
    );
  }
  for (const error of pageErrors) {
    failures.push(`${prefix}: pageerror: ${error.message}`);
  }
  for (const error of ownHttpErrors) {
    failures.push(`${prefix}: HTTP ${error.status} en recurso propio: ${error.url}`);
  }
  for (const error of ownRequestFailures) {
    failures.push(
      `${prefix}: peticion propia fallida ${error.failure}: ${error.url}`,
    );
  }

  await context.close();
  return {
    ok: failures.length === 0,
    failures,
    render,
    axe: axeSummary,
    screenshot,
    consoleErrors,
    pageErrors,
    ownHttpErrors,
    externalHttpErrors,
    ownRequestFailures,
    externalRequestFailures,
  };
}

function writeSummary(report) {
  const lines = [];
  lines.push(`## QA de navegador (${report.label})`);
  lines.push("");
  lines.push(`- Resultado: **${report.ok ? "OK" : "FALLO"}**`);
  lines.push(`- Objetivo: ${report.baseUrl}`);
  if (report.expectedSha) lines.push(`- SHA esperado: \`${report.expectedSha}\``);
  lines.push(
    `- Paginas: ${report.pages.map((page) => `\`${page.path}\``).join(", ")}`,
  );
  lines.push("");
  lines.push(
    "| Pagina | Viewport | Estado | Axe critical/serious | Errores propios | Consola |",
  );
  lines.push("| --- | --- | --- | --- | --- | --- |");
  for (const page of report.pages) {
    for (const [name, result] of Object.entries(page.viewports)) {
      const axe = result.axe?.counts || {};
      lines.push(
        `| ${page.path} | ${name} | ${result.ok ? "OK" : "FALLO"} | ` +
          `${axe.critical || 0}/${axe.serious || 0} | ` +
          `${result.ownHttpErrors.length + result.ownRequestFailures.length} | ` +
          `${result.consoleErrors.length} |`,
      );
    }
  }
  if (report.failures.length) {
    lines.push("");
    lines.push("### Fallos");
    for (const failure of report.failures) lines.push(`- ${failure}`);
  }
  lines.push("");
  return `${lines.join("\n")}\n`;
}

async function main() {
  const args = parseArgs(process.argv.slice(2));
  const reportDir = resolve(ROOT, args.reportDir);
  mkdirSync(join(reportDir, "screenshots"), { recursive: true });

  let server = null;
  let baseUrl = args.url;
  let mode = "url";
  let pagePaths;
  if (args.dist) {
    const started = await startStaticServer(resolve(ROOT, args.dist));
    server = started.server;
    baseUrl = started.url;
    mode = "artifact";
    pagePaths = args.pages.length ? args.pages : discoverHtmlPages(resolve(ROOT, args.dist));
  } else {
    pagePaths = args.pages.length ? args.pages : ["index.html"];
  }
  if (!baseUrl.endsWith("/")) baseUrl = `${baseUrl}/`;

  const report = {
    issue: 80,
    label: args.label,
    mode,
    baseUrl,
    expectedSha: args.expectedSha,
    generatedAt: new Date().toISOString(),
    browser: "chromium",
    pages: [],
    failures: [],
    ok: false,
  };

  let exitCode = 1;
  let browser = null;
  try {
    browser = await chromium.launch({
      headless: true,
      args: ["--no-sandbox", "--disable-dev-shm-usage"],
    });
    for (const pageRel of pagePaths) {
      const pageId = slugify(pageRel);
      const targetUrl = pageUrl(baseUrl, pageRel);
      report.pages.push({ path: pageRel, id: pageId, url: targetUrl, viewports: {} });
      const entry = report.pages[report.pages.length - 1];
      for (const viewport of VIEWPORTS) {
        const result = await inspectViewport(
          browser,
          viewport,
          targetUrl,
          reportDir,
          pageId,
        );
        entry.viewports[viewport.name] = result;
        report.failures.push(...result.failures);
      }
    }
    report.ok = report.failures.length === 0;
    exitCode = report.ok ? 0 : 1;
  } catch (error) {
    report.failures.push(`error general de QA: ${error.message}`);
    exitCode = 2;
  } finally {
    if (browser) await browser.close().catch(() => {});
    if (server) await new Promise((resolvePromise) => server.close(resolvePromise));
  }

  const reportPath = join(reportDir, "report.json");
  writeFileSync(reportPath, `${JSON.stringify(report, null, 2)}\n`, "utf-8");
  const summary = writeSummary(report);
  writeFileSync(join(reportDir, "summary.md"), summary, "utf-8");
  if (process.env.GITHUB_STEP_SUMMARY) {
    appendFileSync(process.env.GITHUB_STEP_SUMMARY, summary, "utf-8");
  }
  process.stdout.write(summary);
  process.stdout.write(`Informe: ${reportPath}\n`);
  process.exit(exitCode);
}

main().catch((error) => {
  console.error(`ERROR: ${error.stack || error.message}`);
  process.exit(2);
});
