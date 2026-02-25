/**
 * 3D Visualization - Browser Console Test Script
 *
 * USAGE:
 * 1. Open http://localhost:7420/3d-prototype in browser
 * 2. Open DevTools Console (F12)
 * 3. Copy and paste this entire script
 * 4. Run: await runQATests()
 *
 * This will verify:
 * - Data structure integrity
 * - Color diversity
 * - Field presence
 * - Edge case handling
 */

async function runQATests() {
    console.log('=== 3D VIZ QA TESTS - BROWSER CONSOLE ===\n');

    const results = {
        passed: 0,
        failed: 0,
        warnings: 0,
        tests: []
    };

    function test(name, condition, severity = 'error') {
        const status = condition ? 'PASS' : (severity === 'warning' ? 'WARN' : 'FAIL');
        const icon = condition ? '✅' : (severity === 'warning' ? '⚠️' : '❌');

        console.log(`${icon} ${name}: ${status}`);

        results.tests.push({ name, status, condition });

        if (condition) {
            results.passed++;
        } else if (severity === 'warning') {
            results.warnings++;
        } else {
            results.failed++;
        }

        return condition;
    }

    // TEST SUITE 1: Global Variables Check
    console.log('\n--- TS1: Global Variables ---');
    test('currentProject exists', typeof currentProject !== 'undefined');
    test('nodes array exists', Array.isArray(nodes));
    test('scene exists', typeof scene !== 'undefined');
    test('camera exists', typeof camera !== 'undefined');
    test('renderer exists', typeof renderer !== 'undefined');

    // TEST SUITE 2: Project Data Verification
    console.log('\n--- TS2: Project Data Structure ---');

    if (currentProject) {
        const project = currentProject.project || currentProject;

        test('Project has name', !!project.name);
        test('Project has components', Array.isArray(project.components));
        test('Components count > 0', project.components.length > 0);

        console.log(`📊 Project: ${project.name}`);
        console.log(`📦 Components: ${project.components.length}`);

        // Analyze components
        let totalSections = 0;
        let colors = new Set();
        let missingColors = 0;
        let missingLanguages = 0;
        let missingPaths = 0;

        project.components.forEach(comp => {
            const sections = comp.structure?.sections || [];
            totalSections += sections.length;

            // Check component fields
            if (!comp.languages) missingLanguages++;
            if (!comp.file_path) missingPaths++;

            // Check section colors
            sections.forEach(sec => {
                if (sec.color) {
                    colors.add(sec.color);
                } else {
                    missingColors++;
                }
            });
        });

        console.log(`📐 Total sections: ${totalSections}`);
        console.log(`🎨 Unique colors: ${colors.size}`);

        test('Total sections > 0', totalSections > 0);
        test('Unique colors > 1 (NOT all green!)', colors.size > 1);
        test('Unique colors > 5', colors.size > 5);
        test('All sections have colors', missingColors === 0);
        test('Components have languages', missingLanguages === 0);
        test('Components have file_path', missingPaths === 0);

        // TEST SUITE 3: Color Diversity Analysis
        console.log('\n--- TS3: Color Diversity ---');

        const colorArray = Array.from(colors);
        const colorCounts = {};

        project.components.forEach(comp => {
            comp.structure?.sections?.forEach(sec => {
                if (sec.color) {
                    colorCounts[sec.color] = (colorCounts[sec.color] || 0) + 1;
                }
            });
        });

        const sortedColors = Object.entries(colorCounts)
            .sort((a, b) => b[1] - a[1])
            .slice(0, 5);

        console.log('🎨 Top 5 colors:');
        sortedColors.forEach(([color, count]) => {
            console.log(`  ${color}: ${count} sections`);
        });

        test('Not all same color', Object.keys(colorCounts).length > 1);
        test('Color variety adequate', Object.keys(colorCounts).length >= 5);

        // TEST SUITE 4: Field Validation
        console.log('\n--- TS4: Component Fields ---');

        const sampleComp = project.components[1] || project.components[0];

        if (sampleComp) {
            console.log('🔍 Sample component:', sampleComp.name || sampleComp.id);

            test('Component has type', !!sampleComp.type);
            test('Component has id', !!sampleComp.id);
            test('Component has name', !!sampleComp.name);
            test('Component has structure', !!sampleComp.structure);

            console.log('  type:', sampleComp.type);
            console.log('  id:', sampleComp.id);
            console.log('  name:', sampleComp.name);
            console.log('  languages:', sampleComp.languages);
            console.log('  file_path:', sampleComp.file_path ? 'present' : 'missing');

            // Check section structure
            const sections = sampleComp.structure?.sections || [];
            if (sections.length > 0) {
                const sampleSec = sections[0];

                console.log('\n🔍 Sample section:', sampleSec.title || sampleSec.id);

                test('Section has id', !!sampleSec.id);
                test('Section has title', !!sampleSec.title);
                test('Section has color', !!sampleSec.color);
                test('Section color is hex', sampleSec.color?.startsWith('#'));
                test('Section has fields', typeof sampleSec.fields === 'object');

                console.log('  id:', sampleSec.id);
                console.log('  title:', sampleSec.title);
                console.log('  color:', sampleSec.color);
                console.log('  fields:', Object.keys(sampleSec.fields || {}).length);
            }
        }

    } else {
        console.log('⚠️ No project loaded. Load a project first!');
    }

    // TEST SUITE 5: 3D Scene Verification
    console.log('\n--- TS5: 3D Scene State ---');

    test('Nodes array populated', nodes.length > 0);
    test('Scene has children', scene?.children.length > 0);
    test('Renderer initialized', !!renderer?.domElement);

    console.log(`🎯 3D nodes created: ${nodes.length}`);
    console.log(`🌍 Scene objects: ${scene?.children.length}`);

    // TEST SUITE 6: Performance Metrics
    console.log('\n--- TS6: Performance ---');

    if (typeof fpsHistory !== 'undefined' && fpsHistory.length > 0) {
        const avgFps = fpsHistory.reduce((a, b) => a + b, 0) / fpsHistory.length;

        console.log(`⚡ Average FPS: ${avgFps.toFixed(1)}`);

        test('FPS > 30', avgFps > 30);
        test('FPS > 45', avgFps > 45, 'warning');
        test('FPS > 55', avgFps > 55, 'warning');
    } else {
        console.log('⚠️ FPS data not available yet');
    }

    // Memory info (if available)
    if (performance.memory) {
        const memMB = (performance.memory.usedJSHeapSize / 1024 / 1024).toFixed(2);
        console.log(`💾 Memory used: ${memMB} MB`);

        test('Memory < 500MB', performance.memory.usedJSHeapSize < 500 * 1024 * 1024, 'warning');
    }

    // TEST SUITE 7: Edge Cases
    console.log('\n--- TS7: Edge Cases ---');

    if (currentProject) {
        const project = currentProject.project || currentProject;

        // Check for empty sections
        const emptyComps = project.components.filter(c =>
            !c.structure?.sections || c.structure.sections.length === 0
        );

        console.log(`📦 Components with 0 sections: ${emptyComps.length}`);
        test('All components have sections', emptyComps.length === 0, 'warning');

        // Check for long paths
        const longPaths = project.components.filter(c =>
            c.file_path && c.file_path.length > 100
        );

        console.log(`📁 Components with long paths (>100): ${longPaths.length}`);

        // Check color format
        const invalidColors = [];
        project.components.forEach(comp => {
            comp.structure?.sections?.forEach(sec => {
                if (sec.color && !sec.color.match(/^#[0-9A-Fa-f]{6}$/)) {
                    invalidColors.push(sec.color);
                }
            });
        });

        test('All colors valid hex format', invalidColors.length === 0);

        if (invalidColors.length > 0) {
            console.log('⚠️ Invalid color formats:', invalidColors);
        }
    }

    // SUMMARY
    console.log('\n=== TEST SUMMARY ===');
    console.log(`✅ Passed: ${results.passed}`);
    console.log(`❌ Failed: ${results.failed}`);
    console.log(`⚠️ Warnings: ${results.warnings}`);
    console.log(`📊 Total: ${results.tests.length}`);

    const passRate = ((results.passed / results.tests.length) * 100).toFixed(1);
    console.log(`📈 Pass Rate: ${passRate}%`);

    if (results.failed === 0) {
        console.log('\n🎉 ALL CRITICAL TESTS PASSED!');
    } else {
        console.log('\n⚠️ SOME TESTS FAILED - Review above');
    }

    return results;
}

// Helper: Test specific project
async function testProject(projectId) {
    console.log(`\n=== Testing Project: ${projectId} ===\n`);

    // Simulate load button click
    const select = document.getElementById('project-select');
    const loadBtn = document.getElementById('load-btn');

    if (select && loadBtn) {
        select.value = projectId;
        loadBtn.click();

        // Wait for load
        await new Promise(resolve => setTimeout(resolve, 2000));

        // Run tests
        return await runQATests();
    } else {
        console.error('❌ Could not find UI elements');
    }
}

// Helper: Test all synthetic projects
async function testAllSynthetic() {
    console.log('=== TESTING ALL SYNTHETIC PROJECTS ===\n');

    const sizes = [10, 50, 100];
    const results = [];

    for (const size of sizes) {
        console.log(`\n--- Testing synthetic:${size} ---`);
        const result = await testProject(`synthetic:${size}`);
        results.push({ size, result });

        // Wait between tests
        await new Promise(resolve => setTimeout(resolve, 1000));
    }

    console.log('\n=== SYNTHETIC TESTS SUMMARY ===');
    results.forEach(({ size, result }) => {
        const status = result.failed === 0 ? '✅' : '❌';
        console.log(`${status} synthetic:${size} - Passed: ${result.passed}/${result.tests.length}`);
    });
}

// Helper: Check color swatches
function verifyColorSwatches() {
    console.log('=== COLOR SWATCH VERIFICATION ===\n');

    if (!currentProject) {
        console.log('⚠️ No project loaded');
        return;
    }

    const project = currentProject.project || currentProject;
    const colors = new Set();
    const colorExamples = [];

    project.components.forEach(comp => {
        comp.structure?.sections?.forEach(sec => {
            if (sec.color && !colors.has(sec.color)) {
                colors.add(sec.color);
                colorExamples.push({
                    color: sec.color,
                    section: sec.title,
                    component: comp.name
                });
            }
        });
    });

    console.log(`Found ${colors.size} unique colors\n`);

    colorExamples.slice(0, 10).forEach(ex => {
        console.log(`%c  ${ex.color}  %c ${ex.section} (${ex.component})`,
            `background: ${ex.color}; color: white; padding: 2px 10px; border-radius: 3px;`,
            'color: inherit;'
        );
    });
}

console.log('✅ QA Test Scripts Loaded!');
console.log('\nAvailable commands:');
console.log('  await runQATests()              - Run all tests on current project');
console.log('  await testProject("tejl-agency") - Test specific project');
console.log('  await testAllSynthetic()        - Test all synthetic projects');
console.log('  verifyColorSwatches()           - Visual color verification');
console.log('\nLoad a project first, then run: await runQATests()');
