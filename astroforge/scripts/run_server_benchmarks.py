#!/usr/bin/env python3
"""
Server-Side Performance Benchmarks
WO-033 Phase 2 - API Performance Testing

Tests what can be measured without a browser:
- API response times
- Data parsing times
- Payload sizes
- Node count complexity
"""

import json
import time
from pathlib import Path
from statistics import mean, median, stdev

import requests


class Colors:
    GREEN = "\033[92m"
    BLUE = "\033[94m"
    YELLOW = "\033[93m"
    RESET = "\033[0m"


def measure_api_response(url, iterations=10):
    """Measure API response time over multiple iterations"""
    times = []

    for _ in range(iterations):
        start = time.perf_counter()
        response = requests.get(url, timeout=10)
        elapsed = (time.perf_counter() - start) * 1000  # Convert to ms

        if response.status_code == 200:
            times.append(elapsed)
        else:
            print(f"Error: {response.status_code}")
            return None

    return {
        "avg": mean(times),
        "median": median(times),
        "min": min(times),
        "max": max(times),
        "stdev": stdev(times) if len(times) > 1 else 0,
    }


def analyze_dataset(data):
    """Analyze dataset complexity"""
    components = data.get("project", {}).get("components", [])

    pages = [c for c in components if c.get("type") == "page"]
    config_items = [c for c in components if c.get("type") == "config"]

    total_sections = 0
    total_components = 0

    for page in pages:
        sections = page.get("structure", {}).get("sections", [])
        total_sections += len(sections)

        for section in sections:
            comps = section.get("components", [])
            total_components += len(comps)

    total_nodes = len(config_items) + len(pages) + total_sections + total_components

    return {
        "pages": len(pages),
        "sections": total_sections,
        "components": total_components,
        "total_nodes": total_nodes,
    }


def main():
    print(f"\n{Colors.BLUE}{'=' * 70}{Colors.RESET}")
    print(f"{Colors.BLUE}WO-033 Phase 2 - Server-Side Performance Benchmarks{Colors.RESET}")
    print(f"{Colors.BLUE}{'=' * 70}{Colors.RESET}\n")

    base_url = "http://localhost:7420"

    # Test configurations
    tests = [
        {"size": 10, "name": "Synthetic 10 Pages", "expected_nodes": 215},
        {"size": 50, "name": "Synthetic 50 Pages", "expected_nodes": 1113},
        {"size": 100, "name": "Synthetic 100 Pages", "expected_nodes": 2213},
        {"size": 200, "name": "Synthetic 200 Pages", "expected_nodes": 4412},
    ]

    results = []

    for test in tests:
        print(f"\n{Colors.GREEN}Testing: {test['name']}{Colors.RESET}")
        print(f"Expected nodes: {test['expected_nodes']}")

        url = f"{base_url}/api/synthetic/{test['size']}"

        # Warm-up request
        print("Warming up...", end=" ")
        requests.get(url, timeout=10)
        print("✓")

        # Measure response times
        print("Measuring API response times (10 iterations)...", end=" ")
        timing = measure_api_response(url, iterations=10)
        print("✓")

        # Get data for analysis
        response = requests.get(url, timeout=10)
        data = response.json()

        # Analyze complexity
        analysis = analyze_dataset(data)

        # Calculate payload size
        payload_size_kb = len(response.content) / 1024

        # Store results
        result = {
            "test": test["name"],
            "size": test["size"],
            "expected_nodes": test["expected_nodes"],
            "actual_nodes": analysis["total_nodes"],
            "pages": analysis["pages"],
            "sections": analysis["sections"],
            "components": analysis["components"],
            "api_response_ms": {
                "avg": round(timing["avg"], 2),
                "median": round(timing["median"], 2),
                "min": round(timing["min"], 2),
                "max": round(timing["max"], 2),
                "stdev": round(timing["stdev"], 2),
            },
            "payload_size_kb": round(payload_size_kb, 2),
        }

        results.append(result)

        # Display results
        print(
            f"\n  Nodes: {analysis['total_nodes']} ({analysis['pages']} pages, {analysis['sections']} sections, {analysis['components']} components)"
        )
        print(
            f"  API Response: {timing['avg']:.2f}ms avg ({timing['min']:.2f}-{timing['max']:.2f}ms range)"
        )
        print(f"  Payload Size: {payload_size_kb:.2f} KB")
        print(f"  Complexity: {analysis['total_nodes'] / timing['avg']:.0f} nodes/ms")

    # Summary report
    print(f"\n{Colors.BLUE}{'=' * 70}{Colors.RESET}")
    print(f"{Colors.BLUE}Performance Summary{Colors.RESET}")
    print(f"{Colors.BLUE}{'=' * 70}{Colors.RESET}\n")

    print("┌────────────────────┬───────────┬──────────────┬───────────────┬──────────┐")
    print("│ Test               │ Nodes     │ API Time (ms)│ Payload (KB)  │ Rate     │")
    print("├────────────────────┼───────────┼──────────────┼───────────────┼──────────┤")

    for r in results:
        test = r["test"].ljust(18)
        nodes = str(r["actual_nodes"]).rjust(9)
        api_time = f"{r['api_response_ms']['avg']:.2f}".rjust(12)
        payload = f"{r['payload_size_kb']:.2f}".rjust(13)
        rate = f"{r['actual_nodes'] / r['api_response_ms']['avg']:.0f} n/ms".rjust(8)
        print(f"│ {test} │ {nodes} │ {api_time} │ {payload} │ {rate} │")

    print("└────────────────────┴───────────┴──────────────┴───────────────┴──────────┘")

    # Performance analysis
    print(f"\n{Colors.BLUE}Analysis:{Colors.RESET}\n")

    # API response scaling
    api_times = [r["api_response_ms"]["avg"] for r in results]
    nodes = [r["actual_nodes"] for r in results]

    print("  API Response Time Scaling:")
    print(f"    215 nodes:   {api_times[0]:.2f}ms")
    print(f"    1113 nodes:  {api_times[1]:.2f}ms ({api_times[1]/api_times[0]:.1f}x)")
    print(f"    2213 nodes:  {api_times[2]:.2f}ms ({api_times[2]/api_times[0]:.1f}x)")
    print(f"    4412 nodes:  {api_times[3]:.2f}ms ({api_times[3]/api_times[0]:.1f}x)")

    print("\n  Data Transfer Efficiency:")
    for r in results:
        bytes_per_node = (r["payload_size_kb"] * 1024) / r["actual_nodes"]
        print(f"    {r['test']}: {bytes_per_node:.1f} bytes/node")

    # Theoretical rendering complexity
    print(f"\n{Colors.BLUE}Theoretical 3D Rendering Complexity:{Colors.RESET}\n")

    for r in results:
        # Estimate draw calls (each node type needs separate material/geometry)
        # Pages (1 type) + Sections (30+ types) + Components (5+ types) ≈ 36 draw calls per frame
        # But with instancing could reduce to ~10
        estimated_draw_calls = 10 + (r["actual_nodes"] // 100)  # Rough estimate

        print(f"  {r['test']}:")
        print(f"    Nodes: {r['actual_nodes']} (geometries to render)")
        print(f"    Estimated draw calls: ~{estimated_draw_calls} per frame")
        print(f"    At 60 FPS: {estimated_draw_calls * 60} draw calls/sec")

        # Performance prediction (very rough heuristic)
        if r["actual_nodes"] < 500:
            prediction = "60 FPS (excellent)"
        elif r["actual_nodes"] < 1500:
            prediction = "50-60 FPS (good)"
        elif r["actual_nodes"] < 3000:
            prediction = "40-55 FPS (acceptable)"
        else:
            prediction = "30-45 FPS (may need optimization)"

        print(f"    {Colors.YELLOW}Predicted FPS: {prediction}{Colors.RESET}")

    # Export results
    output_file = (
        Path(__file__).parent.parent
        / "PROJECT-INTERNAL"
        / "DOCUMENTS"
        / "server-benchmark-results.json"
    )
    with open(output_file, "w") as f:
        json.dump(
            {"timestamp": time.strftime("%Y-%m-%d %H:%M:%S"), "results": results}, f, indent=2
        )

    print(f"\n{Colors.GREEN}✅ Results saved to: {output_file.name}{Colors.RESET}")
    print(f"\n{Colors.YELLOW}⚠️  Note: FPS and WebGL memory require browser testing{Colors.RESET}")
    print("   Open http://localhost:7420/3d-prototype and run: benchmark.start()\n")


if __name__ == "__main__":
    main()
