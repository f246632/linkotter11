/**
 * Automated Performance Benchmark Runner
 * WO-033 Phase 2 - Performance Testing
 *
 * This script automates the testing of all synthetic datasets and collects
 * performance metrics for the 3D visualization.
 */

class BenchmarkRunner {
    constructor() {
        this.results = [];
        this.currentTest = 0;
        this.isRunning = false;

        // Test configurations
        this.tests = [
            { id: 'synthetic_10', name: 'Synthetic 10 Pages', expectedNodes: 215 },
            { id: 'synthetic_50', name: 'Synthetic 50 Pages', expectedNodes: 1113 },
            { id: 'synthetic_100', name: 'Synthetic 100 Pages', expectedNodes: 2213 },
            { id: 'synthetic_200', name: 'Synthetic 200 Pages', expectedNodes: 4412 }
        ];

        // Metrics collection
        this.metrics = {
            fps: [],
            memory: [],
            geometries: 0,
            textures: 0,
            renderTime: 0,
            nodeCount: 0
        };

        // Timing
        this.startTime = 0;
        this.samplingInterval = null;
        this.samplingDuration = 5000; // 5 seconds of FPS sampling (reduced for faster benchmarking)
    }

    /**
     * Start automated benchmark suite
     */
    async start() {
        if (this.isRunning) {
            console.warn('⚠️ Benchmark already running');
            return;
        }

        console.log('🚀 Starting Automated Benchmark Suite');
        console.log('━'.repeat(60));

        this.isRunning = true;
        this.results = [];
        this.currentTest = 0;

        // Run each test sequentially
        for (let i = 0; i < this.tests.length; i++) {
            this.currentTest = i;
            await this.runTest(this.tests[i]);

            // Wait between tests for cleanup
            if (i < this.tests.length - 1) {
                console.log('⏸️  Waiting 2s before next test...\n');
                await this.sleep(2000);
            }
        }

        this.isRunning = false;
        this.generateReport();
    }

    /**
     * Run a single benchmark test
     */
    async runTest(test) {
        console.log(`\n📊 Test ${this.currentTest + 1}/${this.tests.length}: ${test.name}`);
        console.log(`   Expected nodes: ${test.expectedNodes}`);
        console.log('   Loading dataset...');

        // Reset metrics
        this.metrics = {
            fps: [],
            memory: [],
            geometries: 0,
            textures: 0,
            renderTime: 0,
            nodeCount: 0
        };

        try {
            // Load the project
            this.startTime = performance.now();
            await this.loadProject(test.id);

            const loadTime = performance.now() - this.startTime;
            this.metrics.renderTime = Math.round(loadTime);

            console.log(`   ✅ Loaded in ${this.metrics.renderTime}ms`);

            // Wait for scene to stabilize
            await this.sleep(500);

            // Collect performance metrics
            await this.collectMetrics();

            // Calculate statistics
            const result = this.calculateResults(test);
            this.results.push(result);

            // Display results
            this.displayTestResult(result);

        } catch (error) {
            console.error(`   ❌ Test failed: ${error.message}`);
            this.results.push({
                test: test.name,
                status: 'FAILED',
                error: error.message
            });
        }
    }

    /**
     * Load a project by ID
     */
    async loadProject(projectId) {
        // Check if we're in the 3D prototype context
        if (typeof window.loadProject !== 'function') {
            throw new Error('Not running in 3D prototype context - loadProject function not found');
        }

        // Convert synthetic_50 -> synthetic:50 format
        const syntheticId = projectId.replace('synthetic_', 'synthetic:');

        // Call the existing loadProject function from 3d-viz.js
        await window.loadProject(syntheticId);
    }

    /**
     * Collect performance metrics over sampling duration
     */
    async collectMetrics() {
        console.log(`   📈 Collecting metrics for ${this.samplingDuration / 1000}s...`);

        return new Promise((resolve) => {
            const sampleCount = 100; // Sample 100 times
            const sampleInterval = this.samplingDuration / sampleCount;
            let samples = 0;

            const interval = setInterval(() => {
                // Collect FPS from HUD
                const fpsElement = document.getElementById('hud-fps');
                if (fpsElement) {
                    const fps = parseFloat(fpsElement.textContent);
                    if (!isNaN(fps)) {
                        this.metrics.fps.push(fps);
                    }
                }

                // Collect memory from HUD
                const memElement = document.getElementById('hud-memory');
                if (memElement) {
                    const memText = memElement.textContent;
                    const memValue = parseFloat(memText);
                    if (!isNaN(memValue)) {
                        this.metrics.memory.push(memValue);
                    }
                }

                // Collect geometry/texture counts
                const geoElement = document.getElementById('hud-geometries');
                const texElement = document.getElementById('hud-textures');
                if (geoElement) this.metrics.geometries = parseInt(geoElement.textContent) || 0;
                if (texElement) this.metrics.textures = parseInt(texElement.textContent) || 0;

                // Collect node count from stats
                const nodeElement = document.getElementById('stat-nodes');
                if (nodeElement) {
                    this.metrics.nodeCount = parseInt(nodeElement.textContent) || 0;
                }

                samples++;
                if (samples >= sampleCount) {
                    clearInterval(interval);
                    resolve();
                }
            }, sampleInterval);
        });
    }

    /**
     * Calculate statistics from collected metrics
     */
    calculateResults(test) {
        const fpsAvg = this.average(this.metrics.fps);
        const fpsMin = Math.min(...this.metrics.fps);
        const fpsMax = Math.max(...this.metrics.fps);

        const memAvg = this.average(this.metrics.memory);
        const memMax = Math.max(...this.metrics.memory);

        // Determine status
        let status = 'EXCELLENT';
        if (fpsAvg < 60 && fpsAvg >= 45) status = 'GOOD';
        if (fpsAvg < 45 && fpsAvg >= 30) status = 'ACCEPTABLE';
        if (fpsAvg < 30) status = 'POOR';

        return {
            test: test.name,
            testId: test.id,
            expectedNodes: test.expectedNodes,
            actualNodes: this.metrics.nodeCount,
            fps: {
                avg: Math.round(fpsAvg),
                min: Math.round(fpsMin),
                max: Math.round(fpsMax)
            },
            memory: {
                avg: Math.round(memAvg * 10) / 10,
                max: Math.round(memMax * 10) / 10
            },
            renderTime: this.metrics.renderTime,
            geometries: this.metrics.geometries,
            textures: this.metrics.textures,
            status: status
        };
    }

    /**
     * Display single test result
     */
    displayTestResult(result) {
        console.log('   ━'.repeat(30));
        console.log(`   Status: ${this.getStatusEmoji(result.status)} ${result.status}`);
        console.log(`   Nodes: ${result.actualNodes} (expected: ${result.expectedNodes})`);
        console.log(`   FPS: ${result.fps.avg} avg (${result.fps.min}-${result.fps.max} range)`);
        console.log(`   Memory: ${result.memory.avg} MB avg (${result.memory.max} MB peak)`);
        console.log(`   Render Time: ${result.renderTime}ms`);
        console.log(`   Geometries: ${result.geometries} | Textures: ${result.textures}`);
    }

    /**
     * Generate final benchmark report
     */
    generateReport() {
        console.log('\n');
        console.log('═'.repeat(60));
        console.log('📋 BENCHMARK REPORT - WO-033 Phase 2');
        console.log('═'.repeat(60));
        console.log('');

        // Summary table
        console.log('Summary:');
        console.log('┌─────────────────────┬──────────┬─────────┬────────────┬────────────┐');
        console.log('│ Test                │ Nodes    │ FPS Avg │ Memory Avg │ Status     │');
        console.log('├─────────────────────┼──────────┼─────────┼────────────┼────────────┤');

        this.results.forEach(r => {
            const test = r.test.padEnd(19);
            const nodes = String(r.actualNodes).padStart(8);
            const fps = String(r.fps.avg).padStart(7);
            const mem = String(r.memory.avg + ' MB').padStart(10);
            const status = (this.getStatusEmoji(r.status) + ' ' + r.status).padEnd(10);
            console.log(`│ ${test} │ ${nodes} │ ${fps} │ ${mem} │ ${status} │`);
        });

        console.log('└─────────────────────┴──────────┴─────────┴────────────┴────────────┘');
        console.log('');

        // Performance analysis
        console.log('Performance Analysis:');
        this.results.forEach((r, i) => {
            console.log(`\n${i + 1}. ${r.test}:`);
            console.log(`   • ${r.actualNodes} nodes rendered in ${r.renderTime}ms`);
            console.log(`   • FPS: ${r.fps.avg} average (${r.fps.min} min, ${r.fps.max} max)`);
            console.log(`   • Memory: ${r.memory.avg} MB average (${r.memory.max} MB peak)`);
            console.log(`   • Verdict: ${r.status}`);
        });

        // Recommendations
        console.log('\n');
        console.log('Recommendations:');

        const poorTests = this.results.filter(r => r.status === 'POOR');
        const acceptableTests = this.results.filter(r => r.status === 'ACCEPTABLE');

        if (poorTests.length > 0) {
            console.log('⚠️  Performance optimization required for:');
            poorTests.forEach(t => console.log(`   - ${t.test} (${t.fps.avg} FPS)`));
            console.log('   Suggested: Implement LOD, instancing, or culling');
        }

        if (acceptableTests.length > 0) {
            console.log('⚡ Acceptable but could be improved:');
            acceptableTests.forEach(t => console.log(`   - ${t.test} (${t.fps.avg} FPS)`));
            console.log('   Suggested: Minor optimizations for smoother experience');
        }

        // Export results
        console.log('\n');
        console.log('📥 Export Results:');
        console.log('   Run: benchmark.exportResults() to download JSON');

        // Store results for export
        window.benchmarkResults = {
            timestamp: new Date().toISOString(),
            tests: this.results,
            summary: {
                totalTests: this.results.length,
                passed: this.results.filter(r => r.status !== 'POOR').length,
                failed: this.results.filter(r => r.status === 'POOR').length
            }
        };
    }

    /**
     * Export results to JSON file
     */
    exportResults() {
        if (!window.benchmarkResults) {
            console.error('No results to export. Run benchmark.start() first.');
            return;
        }

        const blob = new Blob([JSON.stringify(window.benchmarkResults, null, 2)], {
            type: 'application/json'
        });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `benchmark-results-${Date.now()}.json`;
        a.click();
        URL.revokeObjectURL(url);

        console.log('✅ Results exported');
    }

    // Helper methods
    getStatusEmoji(status) {
        const emojis = {
            'EXCELLENT': '✅',
            'GOOD': '👍',
            'ACCEPTABLE': '⚠️',
            'POOR': '❌',
            'FAILED': '💥'
        };
        return emojis[status] || '❓';
    }

    average(arr) {
        return arr.length > 0 ? arr.reduce((a, b) => a + b, 0) / arr.length : 0;
    }

    sleep(ms) {
        return new Promise(resolve => setTimeout(resolve, ms));
    }
}

// Auto-initialize when loaded
if (typeof window !== 'undefined') {
    window.benchmark = new BenchmarkRunner();
    console.log('🔧 Benchmark Runner loaded. Run: benchmark.start()');
}
