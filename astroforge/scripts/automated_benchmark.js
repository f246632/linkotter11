#!/usr/bin/env node
/**
 * Automated 3D Visualization Performance Benchmark
 * WO-033 Phase 2 - Headless Browser Testing
 *
 * Uses Puppeteer to run benchmarks in headless Chrome and collect FPS metrics
 */

const puppeteer = require('puppeteer');
const fs = require('fs');
const path = require('path');

const BACKEND_URL = 'http://localhost:7420';
const PROTOTYPE_URL = `${BACKEND_URL}/3d-prototype`;
const OUTPUT_DIR = path.join(__dirname, '..', 'PROJECT-INTERNAL', 'DOCUMENTS');

// ANSI colors
const colors = {
    reset: '\x1b[0m',
    blue: '\x1b[94m',
    green: '\x1b[92m',
    yellow: '\x1b[93m',
    red: '\x1b[91m'
};

function log(msg, color = colors.reset) {
    console.log(`${color}${msg}${colors.reset}`);
}

function header(text) {
    log('═'.repeat(70), colors.blue);
    log(text, colors.blue);
    log('═'.repeat(70), colors.blue);
    console.log();
}

async function checkBackend() {
    log('Checking backend availability...', colors.yellow);

    try {
        const response = await fetch(`${BACKEND_URL}/health`);
        if (response.ok) {
            log('✅ Backend is running', colors.green);
            return true;
        }
    } catch (error) {
        log('❌ Backend not running', colors.red);
        log('   Start with: poetry run uvicorn editor.backend.main:app --reload', colors.yellow);
        return false;
    }
}

async function runBenchmark() {
    header('WO-033 Phase 2 - Automated 3D Visualization Benchmark');

    // Check backend
    if (!await checkBackend()) {
        process.exit(1);
    }

    log('Launching headless Chrome...', colors.yellow);

    const browser = await puppeteer.launch({
        headless: 'new',
        args: [
            '--no-sandbox',
            '--disable-setuid-sandbox',
            '--disable-dev-shm-usage',
            '--enable-webgl',
            '--use-gl=swiftshader', // Software WebGL renderer
            '--enable-unsafe-swiftshader',
            '--window-size=1920,1080',
            '--disable-web-security', // Allow loading local resources
            '--ignore-gpu-blocklist'
        ],
        protocolTimeout: 120000 // 2 minutes for long-running benchmarks
    });

    try {
        const page = await browser.newPage();

        // Set viewport
        await page.setViewport({ width: 1920, height: 1080 });

        // Enable console logging from browser (log everything for debugging)
        page.on('console', msg => {
            const text = msg.text();
            // Log benchmark-related messages
            if (text.includes('[3D VIZ]') || text.includes('[Benchmark]') ||
                text.includes('📊') || text.includes('✅') || text.includes('⚠️') || text.includes('❌') ||
                text.includes('Testing:') || text.includes('Test ') || text.includes('Benchmark') ||
                text.includes('Loading') || text.includes('Rendering') || text.includes('Error')) {
                console.log(`  ${text}`);
            }
        });

        // Log any page errors
        page.on('pageerror', error => {
            log(`  ⚠️ Page error: ${error.message}`, colors.yellow);
        });

        // Log failed requests
        page.on('requestfailed', request => {
            log(`  ⚠️ Failed request: ${request.url()}`, colors.yellow);
        });

        log('✅ Browser launched', colors.green);
        log(`Navigating to ${PROTOTYPE_URL}...`, colors.yellow);

        // Navigate to prototype
        await page.goto(PROTOTYPE_URL, {
            waitUntil: 'networkidle0',
            timeout: 30000
        });

        log('✅ Page loaded', colors.green);

        // Wait for benchmark runner to be available
        log('Waiting for benchmark runner...', colors.yellow);
        await page.waitForFunction(() => typeof window.benchmark !== 'undefined', {
            timeout: 10000
        });

        log('✅ Benchmark runner ready', colors.green);
        log('\nStarting automated benchmark suite...', colors.blue);
        log('This will take approximately 30 seconds (5s per test + overhead)\n', colors.yellow);

        // Start benchmark (don't await - it's a long-running operation)
        const startTime = Date.now();

        await page.evaluate(() => {
            // Start benchmark asynchronously (don't return the promise)
            window.benchmark.start();
            return true;
        });

        // Wait for benchmark to complete (with timeout)
        log('Waiting for benchmark completion...', colors.yellow);

        await page.waitForFunction(
            () => window.benchmarkResults !== undefined,
            { timeout: 60000 } // 60 seconds max (4 tests × 5s + overhead)
        );

        const elapsed = Math.round((Date.now() - startTime) / 1000);
        log(`\n✅ Benchmark completed in ${elapsed}s`, colors.green);

        // Extract results
        log('Extracting results...', colors.yellow);

        const results = await page.evaluate(() => {
            return window.benchmarkResults;
        });

        // Save results
        const timestamp = new Date().toISOString().replace(/[:.]/g, '-').slice(0, -5);
        const filename = `benchmark-results-automated-${timestamp}.json`;
        const filepath = path.join(OUTPUT_DIR, filename);

        fs.writeFileSync(filepath, JSON.stringify(results, null, 2));
        log(`✅ Results saved to: ${filename}`, colors.green);

        // Display summary
        header('Benchmark Results Summary');

        console.log('┌─────────────────────┬──────────┬─────────┬────────────┬────────────┐');
        console.log('│ Test                │ Nodes    │ FPS Avg │ Memory Avg │ Status     │');
        console.log('├─────────────────────┼──────────┼─────────┼────────────┼────────────┤');

        results.tests.forEach(test => {
            const name = test.test.padEnd(19);
            const nodes = String(test.actualNodes).padStart(8);
            const fps = String(test.fps.avg).padStart(7);
            const mem = String(test.memory.avg + ' MB').padStart(10);
            const status = test.status.padEnd(10);

            let statusColor = colors.green;
            if (test.status === 'ACCEPTABLE') statusColor = colors.yellow;
            if (test.status === 'POOR') statusColor = colors.red;

            const statusColored = `${statusColor}${status}${colors.reset}`;
            console.log(`│ ${name} │ ${nodes} │ ${fps} │ ${mem} │ ${statusColored} │`);
        });

        console.log('└─────────────────────┴──────────┴─────────┴────────────┴────────────┘');

        // Analysis
        console.log();
        log('Performance Analysis:', colors.blue);
        console.log();

        results.tests.forEach(test => {
            console.log(`  ${test.test}:`);
            console.log(`    • ${test.actualNodes} nodes rendered in ${test.renderTime}ms`);
            console.log(`    • FPS: ${test.fps.avg} avg (${test.fps.min} min, ${test.fps.max} max)`);
            console.log(`    • Memory: ${test.memory.avg} MB avg (${test.memory.max} MB peak)`);

            let statusColor = colors.green;
            let verdict = test.status;
            if (test.status === 'ACCEPTABLE') statusColor = colors.yellow;
            if (test.status === 'POOR') statusColor = colors.red;

            log(`    • Verdict: ${verdict}`, statusColor);
            console.log();
        });

        // Recommendations
        const poorTests = results.tests.filter(t => t.status === 'POOR');
        const acceptableTests = results.tests.filter(t => t.status === 'ACCEPTABLE');

        if (poorTests.length > 0 || acceptableTests.length > 0) {
            log('Recommendations:', colors.blue);
            console.log();
        }

        if (poorTests.length > 0) {
            log('⚠️  Performance optimization required:', colors.red);
            poorTests.forEach(t => console.log(`   - ${t.test} (${t.fps.avg} FPS)`));
            console.log('   Suggested: Implement LOD, instancing, or culling');
            console.log();
        }

        if (acceptableTests.length > 0) {
            log('⚡ Acceptable but could be improved:', colors.yellow);
            acceptableTests.forEach(t => console.log(`   - ${t.test} (${t.fps.avg} FPS)`));
            console.log('   Suggested: Minor optimizations for smoother experience');
            console.log();
        }

        // Final verdict
        const minFPS = Math.min(...results.tests.map(t => t.fps.avg));

        console.log();
        header('Phase 2 Verdict');

        if (minFPS >= 45) {
            log('✅ EXCELLENT - 3D visualization performs well across all dataset sizes', colors.green);
            log('   Recommendation: Proceed to Phase 3 (UX Evaluation)', colors.green);
        } else if (minFPS >= 30) {
            log('⚠️  ACCEPTABLE - Performance adequate but optimization recommended', colors.yellow);
            log('   Recommendation: Consider optimizations, then proceed to Phase 3', colors.yellow);
        } else {
            log('❌ POOR - Significant performance issues detected', colors.red);
            log('   Recommendation: Implement optimizations before Phase 3', colors.red);
        }

        console.log();
        log(`Full results saved to: ${filepath}`, colors.blue);
        console.log();

    } catch (error) {
        log(`\n❌ Benchmark failed: ${error.message}`, colors.red);
        console.error(error);
        process.exit(1);
    } finally {
        await browser.close();
        log('Browser closed', colors.yellow);
    }
}

// Run benchmark
runBenchmark().then(() => {
    process.exit(0);
}).catch(error => {
    log(`\nFatal error: ${error.message}`, colors.red);
    console.error(error);
    process.exit(1);
});
