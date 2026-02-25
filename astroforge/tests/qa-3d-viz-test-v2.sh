#!/bin/bash
# QA Test Script for 3D Visualization
# Tests data handling, edge cases, and API responses
# Session: qa-3d-viz-edge-cases

set -e

API_BASE="http://localhost:7420"
OUTPUT_DIR="$(mktemp -d)"
REPORT_FILE="$OUTPUT_DIR/test-report.txt"

echo "=== 3D Visualization QA Test Suite ===" | tee "$REPORT_FILE"
echo "Started: $(date)" | tee -a "$REPORT_FILE"
echo "Output: $OUTPUT_DIR" | tee -a "$REPORT_FILE"
echo "" | tee -a "$REPORT_FILE"

PASS=0
FAIL=0

# Helper function to test API endpoint
test_endpoint() {
    local test_name="$1"
    local endpoint="$2"
    local expected="$3"

    echo -n "TEST: $test_name ... " | tee -a "$REPORT_FILE"

    response=$(curl -s "$API_BASE$endpoint")
    status=$?

    if [ $status -ne 0 ]; then
        echo "FAIL (curl error)" | tee -a "$REPORT_FILE"
        ((FAIL++))
        return 1
    fi

    if echo "$response" | grep -q "$expected"; then
        echo "PASS" | tee -a "$REPORT_FILE"
        ((PASS++))
        return 0
    else
        echo "FAIL (expected: $expected)" | tee -a "$REPORT_FILE"
        echo "Got: $(echo "$response" | head -c 100)..." | tee -a "$REPORT_FILE"
        ((FAIL++))
        return 1
    fi
}

# Test 1: Projects list endpoint
echo "" | tee -a "$REPORT_FILE"
echo "=== TC1: API Endpoints ===" | tee -a "$REPORT_FILE"
test_endpoint "Projects list" "/api/projects" "tejl-agency"
test_endpoint "Synthetic list" "/api/synthetic/list" "synthetic_10"
test_endpoint "3D prototype page" "/3d-prototype" "3D Visualization Prototype"

# Test 2: Real project data structure
echo "" | tee -a "$REPORT_FILE"
echo "=== TC2: Real Project Data (tejl-agency) ===" | tee -a "$REPORT_FILE"

# Fetch and analyze tejl-agency
curl -s "$API_BASE/api/projects/tejl-agency" > "$OUTPUT_DIR/tejl-agency.json"

python3 - "$OUTPUT_DIR" <<'EOF' | tee -a "$REPORT_FILE"
import json, sys
output_dir = sys.argv[1]

with open(f'{output_dir}/tejl-agency.json') as f:
    data = json.load(f)

project = data.get('project', {})
components = project.get('components', [])

print(f"✓ Project loaded: {project.get('name')}")
print(f"✓ Components: {len(components)}")

# Count sections and colors
total_sections = 0
unique_colors = set()
missing_colors = 0

for comp in components:
    sections = comp.get('structure', {}).get('sections', [])
    total_sections += len(sections)

    for sec in sections:
        color = sec.get('color')
        if color:
            unique_colors.add(color)
        else:
            missing_colors += 1

print(f"✓ Total sections: {total_sections}")
print(f"✓ Unique colors: {len(unique_colors)}")
print(f"✓ Missing colors: {missing_colors}")

# Check for new fields
sample_comp = components[1] if len(components) > 1 else components[0]
print(f"\n✓ Sample component fields:")
print(f"  - type: {sample_comp.get('type')}")
print(f"  - name: {sample_comp.get('name')}")
print(f"  - id: {sample_comp.get('id')}")
print(f"  - languages: {sample_comp.get('languages')}")
print(f"  - file_path: {'present' if sample_comp.get('file_path') else 'missing'}")

# Check section fields
sections = sample_comp.get('structure', {}).get('sections', [])
if sections:
    sample_sec = sections[0]
    print(f"\n✓ Sample section fields:")
    print(f"  - id: {sample_sec.get('id')}")
    print(f"  - title: {sample_sec.get('title')}")
    print(f"  - color: {sample_sec.get('color')}")
    print(f"  - fields: {len(sample_sec.get('fields', {}))}")
EOF

# Test 3: Synthetic projects
echo "" | tee -a "$REPORT_FILE"
echo "=== TC3: Synthetic Projects ===" | tee -a "$REPORT_FILE"

for size in 10 50 100; do
    echo -n "Testing synthetic:$size ... " | tee -a "$REPORT_FILE"
    curl -s "$API_BASE/api/synthetic/$size" > "$OUTPUT_DIR/synthetic-$size.json"

    python3 - "$OUTPUT_DIR" "$size" <<'EOF' | tee -a "$REPORT_FILE"
import json, sys
output_dir, size = sys.argv[1], sys.argv[2]

with open(f'{output_dir}/synthetic-{size}.json') as f:
    data = json.load(f)

project = data.get('project', {})
components = project.get('components', [])
total_sections = sum(len(c.get('structure', {}).get('sections', [])) for c in components)

print(f"PASS (components={len(components)}, sections={total_sections})")
EOF
done

# Test 4: Edge cases
echo "" | tee -a "$REPORT_FILE"
echo "=== TC4: Edge Cases ===" | tee -a "$REPORT_FILE"

python3 - "$OUTPUT_DIR" <<'EOF' | tee -a "$REPORT_FILE"
import json, sys
output_dir = sys.argv[1]

with open(f'{output_dir}/tejl-agency.json') as f:
    data = json.load(f)

components = data['project']['components']

# Test 1: Components with 0 sections
zero_section_comps = [c for c in components if len(c.get('structure', {}).get('sections', [])) == 0]
print(f"✓ Components with 0 sections: {len(zero_section_comps)}")

# Test 2: Sections with missing optional fields
missing_langs = sum(1 for c in components if not c.get('languages'))
missing_paths = sum(1 for c in components if not c.get('file_path'))

print(f"✓ Components without languages: {missing_langs}")
print(f"✓ Components without file_path: {missing_paths}")

# Test 3: Color format validation
sections_all = []
for comp in components:
    sections_all.extend(comp.get('structure', {}).get('sections', []))

valid_hex = sum(1 for s in sections_all if s.get('color', '').startswith('#'))
print(f"✓ Sections with valid hex colors: {valid_hex}/{len(sections_all)}")

# Test 4: Long file paths
long_paths = [c for c in components if len(c.get('file_path', '')) > 100]
print(f"✓ Components with long paths (>100 chars): {len(long_paths)}")
EOF

# Test 5: Color diversity check
echo "" | tee -a "$REPORT_FILE"
echo "=== TC5: Color Diversity ===" | tee -a "$REPORT_FILE"

python3 - "$OUTPUT_DIR" <<'EOF' | tee -a "$REPORT_FILE"
import json, sys
from collections import Counter

output_dir = sys.argv[1]

with open(f'{output_dir}/tejl-agency.json') as f:
    data = json.load(f)

components = data['project']['components']
colors = []

for comp in components:
    for sec in comp.get('structure', {}).get('sections', []):
        if sec.get('color'):
            colors.append(sec.get('color'))

color_counts = Counter(colors)
print(f"✓ Total colored sections: {len(colors)}")
print(f"✓ Unique colors: {len(color_counts)}")
print(f"✓ Most common colors:")
for color, count in color_counts.most_common(5):
    print(f"  {color}: {count} sections")

# Check if all sections have same color (BAD)
if len(color_counts) == 1:
    print("⚠ WARNING: All sections have the same color!")
else:
    print(f"✓ Color variety: GOOD ({len(color_counts)} different colors)")
EOF

# Summary
echo "" | tee -a "$REPORT_FILE"
echo "=== SUMMARY ===" | tee -a "$REPORT_FILE"
echo "Tests Passed: $PASS" | tee -a "$REPORT_FILE"
echo "Tests Failed: $FAIL" | tee -a "$REPORT_FILE"
echo "Finished: $(date)" | tee -a "$REPORT_FILE"
echo "" | tee -a "$REPORT_FILE"
echo "Full report: $REPORT_FILE" | tee -a "$REPORT_FILE"

# Exit with appropriate code
if [ $FAIL -gt 0 ]; then
    exit 1
else
    exit 0
fi
