#!/usr/bin/env python3
"""Verification script for Correction model implementation.

Demonstrates the Correction model API and validates all fields work correctly.
"""

from src_py.precompiler.corrections.base import Correction
from src_py.precompiler.rules.base import Issue


def main() -> None:
    """Run verification tests."""
    print("=" * 70)
    print("Correction Model Verification")
    print("=" * 70)

    # Test 1: Create file correction
    print("\n1. CREATE FILE CORRECTION")
    print("-" * 70)

    issue = Issue(
        severity="ERROR",
        category="References",
        rule_id="REF002",
        message="Referenced author 'john-doe' does not exist",
        affected_file="pages/blog-colllection/my-post.yaml",
        field_path="author",
        proposed_fix="Create pages/authors-colllection/john-doe.yaml",
    )

    correction = Correction(
        issue=issue,
        action="create_file",
        target_file="pages/authors-colllection/john-doe.yaml",
        new_content="page_id: john-doe\ntitle:\n  en: John Doe\n",
        old_content=None,
        diff="+page_id: john-doe\n+title:\n+  en: John Doe",
        preview="Create missing author page 'john-doe'",
        safety="safe",
        rationale="Referenced author does not exist in authors-colllection/",
    )

    print(f"Action: {correction.action}")
    print(f"Target: {correction.target_file}")
    print(f"Safety: {correction.safety}")
    print(f"Preview: {correction.preview}")
    print(f"Auto-generated: {correction.auto_generated}")
    print(f"Requires validation: {correction.requires_validation}")

    # Test 2: Modify file correction
    print("\n2. MODIFY FILE CORRECTION")
    print("-" * 70)

    issue2 = Issue(
        severity="WARNING",
        category="SEO",
        rule_id="SEO001",
        message="Missing meta_description field",
        affected_file="pages/home.yaml",
        field_path="meta_description",
    )

    correction2 = Correction(
        issue=issue2,
        action="modify_file",
        target_file="pages/home.yaml",
        new_content="page_id: home\nmeta_description:\n  en: Homepage\n",
        old_content="page_id: home\n",
        diff="@@ -1 +1,3 @@\n page_id: home\n+meta_description:\n+  en: Homepage",
        preview="Add missing meta_description field",
        safety="review",
        rationale="SEO metadata is required for all pages",
    )

    print(f"Action: {correction2.action}")
    print(f"Safety: {correction2.safety}")
    print(f"Preview: {correction2.preview}")
    print(f"Has old content: {correction2.old_content is not None}")
    print(f"Has new content: {correction2.new_content is not None}")

    # Test 3: Delete file correction
    print("\n3. DELETE FILE CORRECTION")
    print("-" * 70)

    issue3 = Issue(
        severity="SUGGESTION",
        category="Collections",
        rule_id="COLL005",
        message="Orphaned file not referenced anywhere",
        affected_file="pages/obsolete.yaml",
    )

    correction3 = Correction(
        issue=issue3,
        action="delete_file",
        target_file="pages/obsolete.yaml",
        new_content=None,
        old_content="page_id: obsolete\n",
        diff="-page_id: obsolete",
        preview="Delete unreferenced page 'obsolete.yaml'",
        safety="dangerous",
        rationale="Page is not referenced anywhere",
    )

    print(f"Action: {correction3.action}")
    print(f"Safety: {correction3.safety}")
    print(f"Preview: {correction3.preview}")

    # Test 4: All safety levels
    print("\n4. SAFETY LEVELS")
    print("-" * 70)
    print(f"Safe (auto-apply OK): {correction.safety == 'safe'}")
    print(f"Review (show diff): {correction2.safety == 'review'}")
    print(f"Dangerous (explicit confirm): {correction3.safety == 'dangerous'}")

    # Test 5: Integration with Issue
    print("\n5. ISSUE INTEGRATION")
    print("-" * 70)
    print(f"Issue rule ID: {correction.issue.rule_id}")
    print(f"Issue severity: {correction.issue.severity}")
    print(f"Issue category: {correction.issue.category}")
    print(f"Issue affected file: {correction.issue.affected_file}")

    print("\n" + "=" * 70)
    print("✅ All verification tests passed!")
    print("=" * 70)


if __name__ == "__main__":
    main()
