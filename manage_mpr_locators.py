"""
Helper script to copy MPR locators to main website_docs directory
This allows the RAG system to use both MPR locators and existing documentation together
"""
import shutil
from pathlib import Path

def copy_mpr_locators_to_main():
    """Copy MPR locator JSON files to main website_docs directory."""
    source_dir = Path("data/website_docs/mpr_locators")
    dest_dir = Path("data/website_docs")
    
    if not source_dir.exists():
        print(f"❌ Error: Source directory not found: {source_dir}")
        return False
    
    # Get all JSON files (excluding summary)
    json_files = [f for f in source_dir.glob("*.json")]
    
    if not json_files:
        print(f"❌ No JSON files found in {source_dir}")
        return False
    
    print(f"Found {len(json_files)} JSON files to copy")
    print("=" * 60)
    
    copied = 0
    skipped = 0
    
    for json_file in json_files:
        dest_file = dest_dir / json_file.name
        
        # Check if file already exists
        if dest_file.exists():
            print(f"⚠️  Skipping (exists): {json_file.name}")
            skipped += 1
        else:
            shutil.copy2(json_file, dest_file)
            print(f"✓ Copied: {json_file.name}")
            copied += 1
    
    print("=" * 60)
    print(f"Summary: {copied} copied, {skipped} skipped")
    
    # Remind to rebuild vectorstore
    if copied > 0:
        print("\n⚠️  Important: Delete the 'website_vectorstore' directory")
        print("   to force the RAG system to rebuild with new files.")
    
    return True

def remove_mpr_locators_from_main():
    """Remove MPR locator files from main website_docs directory."""
    dest_dir = Path("data/website_docs")
    mpr_files = [
        "landing_page-locators.json",
        "payment-locators.json",
        "select_country-locators.json",
        "choose_template-locators.json",
        "personal_info-locators.json",
        "work_history-locators.json",
        "education-locators.json",
        "skills-locators.json",
        "summary-locators.json",
        "finalize-locators.json",
        "dashboard-locators.json",
        "language-locators.json",
        "certifications-locators.json",
        "additional-locators.json",
        "authentication-locators.json",
        "enhance_ai-locators.json",
        "mobile-locators.json",
        "miscellaneous-locators.json"
    ]
    
    removed = 0
    not_found = 0
    
    print("Removing MPR locator files from main directory...")
    print("=" * 60)
    
    for filename in mpr_files:
        file_path = dest_dir / filename
        if file_path.exists():
            file_path.unlink()
            print(f"✓ Removed: {filename}")
            removed += 1
        else:
            not_found += 1
    
    print("=" * 60)
    print(f"Summary: {removed} removed, {not_found} not found")
    
    if removed > 0:
        print("\n⚠️  Important: Delete the 'website_vectorstore' directory")
        print("   to remove MPR locators from the RAG system.")
    
    return True

def print_usage():
    """Print usage instructions."""
    print("\nMPR Locators Management")
    print("=" * 60)
    print("\nOptions:")
    print("  1. Copy MPR locators to main directory (combine with existing docs)")
    print("  2. Remove MPR locators from main directory (use only existing docs)")
    print("  3. Keep MPR locators separate (use mpr_locators directory)")
    print("\nCurrent Setup:")
    print("  - MPR Locators: data/website_docs/mpr_locators/")
    print("  - Existing Docs: data/website_docs/")
    print("  - Vectorstore: website_vectorstore/")

if __name__ == "__main__":
    print_usage()
    
    print("\n" + "=" * 60)
    choice = input("\nChoose an option (1/2/3 or 'q' to quit): ").strip()
    
    if choice == "1":
        print("\nCopying MPR locators to main directory...")
        copy_mpr_locators_to_main()
    elif choice == "2":
        print("\nRemoving MPR locators from main directory...")
        remove_mpr_locators_from_main()
    elif choice == "3":
        print("\n✓ MPR locators will remain separate in mpr_locators/ directory")
        print("To use them, initialize WebsiteAutomationAgent with:")
        print("  website_docs_dir='data/website_docs/mpr_locators'")
    elif choice.lower() == 'q':
        print("\nExiting...")
    else:
        print("\n❌ Invalid choice. Please run again and select 1, 2, 3, or 'q'")
