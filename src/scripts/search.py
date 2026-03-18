#!/usr/bin/env python3
"""
CybrDesign Search CLI
=====================
Command-line interface for the CybrDesign hybrid search engine.

Usage:
    python search.py <query> [options]
    python search.py "glassmorphism" --domain styles
    python search.py "saas dashboard" --fuzzy
    python search.py "ecommerce" --multi
    python search.py "navigation" --stack react-native

Options:
    --domain, -d     Search in specific domain
    --stack, -s      Search in specific tech stack
    --fuzzy, -f      Use fuzzy matching (typo-tolerant)
    --multi, -m      Search across all domains
    --top, -n        Number of results (default: 10)
    --min-score      Minimum confidence score (default: 0.1)
    --format, -F     Output format: text, json, compact
    --domains        List available domains
    --info           Show domain information
    --version        Show version info
"""

import sys
import json
import argparse
from typing import Optional

# Import the search engine
from core import CybrSearchEngine, search, search_stack, fuzzy_search, search_multi, get_domains


def format_result_text(result: dict, index: int) -> str:
    """Format a single result for text output."""
    item = result['data']
    conf = result['confidence']
    
    # Determine display name based on available fields
    name = (
        item.get('Product Type') or
        item.get('Style Category') or
        item.get('Font Pairing Name') or
        item.get('Pattern Name') or
        item.get('Icon Name') or
        item.get('Data Type') or
        item.get('Issue') or
        item.get('UI_Category') or
        item.get('family') or
        item.get('Guideline') or
        item.get('Category') or
        'Unknown'
    )
    
    # Build confidence bar
    bar_len = int(conf * 20)
    confidence_bar = '█' * bar_len + '░' * (20 - bar_len)
    
    lines = [
        f"{index}. {name}",
        f"   Confidence: {conf:.3f} [{confidence_bar}]"
    ]
    
    # Add type/category if available
    if 'Type' in item:
        lines.append(f"   Type: {item['Type']}")
    if 'Category' in item:
        lines.append(f"   Category: {item['Category']}")
    
    # Add relevant details based on domain
    if 'Keywords' in item:
        kw = item['Keywords']
        if len(kw) > 70:
            kw = kw[:67] + '...'
        lines.append(f"   Keywords: {kw}")
    
    if 'Primary Style Recommendation' in item:
        lines.append(f"   Style: {item['Primary Style Recommendation']}")
    
    if 'Heading Font' in item and 'Body Font' in item:
        lines.append(f"   Fonts: {item['Heading Font']} + {item['Body Font']}")
    
    if 'Description' in item:
        desc = item['Description']
        if len(desc) > 70:
            desc = desc[:67] + '...'
        lines.append(f"   {desc}")
    
    if 'Do' in item and item['Do']:
        do_text = item['Do']
        if len(do_text) > 60:
            do_text = do_text[:57] + '...'
        lines.append(f"   ✓ Do: {do_text}")
    
    # Add debug scores if present
    if 'bm25' in result:
        lines.append(f"   [BM25: {result['bm25']:.3f} | Field: {result.get('field_match', 0):.3f} | Fuzzy: {result.get('fuzzy', 0):.3f}]")
    
    return '\n'.join(lines)


def format_result_compact(result: dict, index: int) -> str:
    """Format a single result in compact mode."""
    item = result['data']
    conf = result['confidence']
    
    name = (
        item.get('Product Type') or
        item.get('Style Category') or
        item.get('Font Pairing Name') or
        item.get('Pattern Name') or
        item.get('Icon Name') or
        item.get('Data Type') or
        item.get('Issue') or
        item.get('UI_Category') or
        item.get('family') or
        item.get('Guideline') or
        'Unknown'
    )
    
    return f"{index}. {name} ({conf:.2f})"


def print_results(results: list, format_mode: str = 'text'):
    """Print search results in specified format."""
    if not results:
        print("❌ No results found")
        return
    
    if format_mode == 'json':
        print(json.dumps(results, indent=2))
        return
    
    print()
    for i, result in enumerate(results, 1):
        if format_mode == 'compact':
            print(format_result_compact(result, i))
        else:
            print(format_result_text(result, i))
            if i < len(results):
                print()  # Empty line between results


def print_multi_results(results_by_domain: dict, format_mode: str = 'text'):
    """Print multi-domain search results."""
    if not results_by_domain:
        print("❌ No results found in any domain")
        return
    
    if format_mode == 'json':
        # Convert to serializable format
        output = {}
        for domain, data in results_by_domain.items():
            output[domain] = {
                'results': data.get('results', []),
                'total_matches': data.get('total_matches', 0)
            }
        print(json.dumps(output, indent=2))
        return
    
    print()
    print("=" * 60)
    print("MULTI-DOMAIN SEARCH RESULTS")
    print("=" * 60)
    
    for domain, data in results_by_domain.items():
        results = data.get('results', [])
        total = data.get('total_matches', 0)
        
        print()
        print(f"📁 {domain.upper().replace('_', '-')}")
        print(f"   Found {total} total matches (showing top {len(results)})")
        print("-" * 40)
        
        for i, result in enumerate(results, 1):
            if format_mode == 'compact':
                print(f"  {format_result_compact(result, i)}")
            else:
                lines = format_result_text(result, i).split('\n')
                for line in lines:
                    print(f"  {line}")
                if i < len(results):
                    print()


def create_parser() -> argparse.ArgumentParser:
    """Create argument parser."""
    parser = argparse.ArgumentParser(
        prog='search.py',
        description='CybrDesign Search CLI - Find design system recommendations',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python search.py "glassmorphism"              # Search all domains
  python search.py "saas" --domain products     # Search in products
  python search.py "nav" --fuzzy                # Fuzzy search for typos
  python search.py "ecommerce" --multi          # Search across all domains
  python search.py "component" --stack react-native
  python search.py "button" --domain icons --top 5
  python search.py "" --domains                 # List all domains
        """
    )
    
    parser.add_argument(
        'query',
        nargs='?',
        help='Search query'
    )
    
    parser.add_argument(
        '--domain', '-d',
        help='Search in specific domain (products, styles, colors, etc.)'
    )
    
    parser.add_argument(
        '--stack', '-s',
        help='Search in specific tech stack (react-native)'
    )
    
    parser.add_argument(
        '--fuzzy', '-f',
        action='store_true',
        help='Use fuzzy matching for typo tolerance'
    )
    
    parser.add_argument(
        '--multi', '-m',
        action='store_true',
        help='Search across all domains simultaneously'
    )
    
    parser.add_argument(
        '--top', '-n',
        type=int,
        default=10,
        help='Maximum number of results (default: 10)'
    )
    
    parser.add_argument(
        '--min-score',
        type=float,
        default=0.1,
        help='Minimum confidence score, 0-1 (default: 0.1)'
    )
    
    parser.add_argument(
        '--format', '-F',
        choices=['text', 'json', 'compact'],
        default='text',
        help='Output format (default: text)'
    )
    
    parser.add_argument(
        '--domains',
        action='store_true',
        help='List available domains'
    )
    
    parser.add_argument(
        '--info',
        help='Show detailed information about a domain'
    )
    
    parser.add_argument(
        '--version', '-v',
        action='store_true',
        help='Show version information'
    )
    
    parser.add_argument(
        '--benchmark',
        action='store_true',
        help='Run benchmark tests'
    )
    
    return parser


def list_domains(engine: CybrSearchEngine):
    """List all available domains."""
    domains = engine.get_domain_list()
    
    print()
    print("📁 AVAILABLE DOMAINS")
    print("=" * 50)
    
    for domain in sorted(domains):
        info = engine.get_domain_info(domain)
        if info:
            print(f"\n  {domain}")
            print(f"    Records: {info['record_count']}")
            print(f"    File: {info['file']}")
            print(f"    ID Field: {info['id_field']}")
    
    print()
    print("💡 Use --info <domain> for detailed field information")


def show_domain_info(engine: CybrSearchEngine, domain: str):
    """Show detailed information about a domain."""
    info = engine.get_domain_info(domain)
    
    if not info:
        print(f"❌ Domain '{domain}' not found")
        print(f"   Available: {', '.join(sorted(engine.get_domain_list()))}")
        return
    
    print()
    print(f"📁 DOMAIN: {domain}")
    print("=" * 50)
    print(f"  Records: {info['record_count']}")
    print(f"  File: {info['file']}")
    print(f"  ID Field: {info['id_field']}")
    print()
    print("  Searchable Fields:")
    for field in info['searchable_fields']:
        print(f"    • {field}")


def run_benchmark(engine: CybrSearchEngine):
    """Run benchmark tests."""
    import time
    
    print()
    print("🏃 RUNNING BENCHMARKS")
    print("=" * 50)
    
    test_queries = [
        ("saas dashboard", None),
        ("glassmorphism", "styles"),
        ("navigation", "icons"),
        ("blue palette", "colors"),
        ("hero section", "landing"),
        ("promise.all", "react_performance"),
    ]
    
    for query, domain in test_queries:
        start = time.time()
        result = engine.search(query, domain, top_n=5)
        elapsed = (time.time() - start) * 1000
        
        dom_str = domain or "auto"
        count = len(result.get('results', []))
        detected = result.get('domain', 'N/A')
        
        print(f"  '{query}' [{dom_str}]: {count} results in {elapsed:.2f}ms (detected: {detected})")
    
    # Fuzzy benchmark
    print()
    print("  Fuzzy matching:")
    fuzzy_queries = [
        ("glasmorphism", "styles"),  # Typo
        ("neumorphisn", "styles"),  # Typo
        ("sas", None),  # Abbreviation
    ]
    
    for query, domain in fuzzy_queries:
        start = time.time()
        result = engine.fuzzy_search(query, domain, top_n=3)
        elapsed = (time.time() - start) * 1000
        
        count = len(result.get('results', []))
        print(f"  '{query}' [fuzzy]: {count} results in {elapsed:.2f}ms")
    
    # Multi-domain benchmark
    print()
    print("  Multi-domain search:")
    start = time.time()
    result = engine.search_multi("design", top_n=3)
    elapsed = (time.time() - start) * 1000
    
    domains_found = len(result.get('results_by_domain', {}))
    print(f"  'design' [multi]: {domains_found} domains in {elapsed:.2f}ms")
    
    print()
    print("✅ Benchmarks complete")


def main():
    """Main entry point."""
    parser = create_parser()
    args = parser.parse_args()
    
    # Initialize search engine
    engine = CybrSearchEngine()
    
    # Handle special commands
    if args.version:
        print("CybrDesign Search CLI v2.0")
        print("Hybrid Search Engine (BM25 + Fuzzy + Weighted Scoring)")
        return 0
    
    if args.domains:
        list_domains(engine)
        return 0
    
    if args.info:
        show_domain_info(engine, args.info)
        return 0
    
    if args.benchmark:
        run_benchmark(engine)
        return 0
    
    # Require query for normal search
    if not args.query:
        parser.print_help()
        print("\n❌ Error: Query required (use --help for usage)")
        return 1
    
    # Execute search based on mode
    try:
        if args.stack:
            # Stack-specific search
            result = engine.search_stack(
                args.stack,
                args.query,
                top_n=args.top,
                min_confidence=args.min_score
            )
            
            if result.get('error'):
                print(f"❌ Error: {result['error']}")
                return 1
            
            print()
            print(f"🔍 Stack: {args.stack}")
            print(f"📊 Query: '{args.query}'")
            print(f"✅ Found {result.get('total_matches', 0)} matches")
            print_results(result.get('results', []), args.format)
            
        elif args.fuzzy:
            # Fuzzy search
            result = engine.fuzzy_search(
                args.query,
                args.domain,
                top_n=args.top
            )
            
            if result.get('error'):
                print(f"❌ Error: {result['error']}")
                return 1
            
            print()
            print(f"🔍 Fuzzy Search")
            print(f"📊 Query: '{args.query}'")
            print(f"📁 Domain: {result.get('domain', 'auto')}")
            print(f"✅ Found {result.get('total_matches', 0)} matches")
            print_results(result.get('results', []), args.format)
            
        elif args.multi:
            # Multi-domain search
            result = engine.search_multi(
                args.query,
                domains=None,  # All domains
                top_n=args.top,
                min_confidence=args.min_score
            )
            
            print()
            print(f"🔍 Multi-Domain Search")
            print(f"📊 Query: '{args.query}'")
            print(f"📁 Domains searched: {len(result.get('domains_searched', []))}")
            print(f"📁 Domains with results: {len(result.get('domains_with_results', []))}")
            print_multi_results(result.get('results_by_domain', {}), args.format)
            
        else:
            # Standard search
            result = engine.search(
                args.query,
                args.domain,
                top_n=args.top,
                min_confidence=args.min_score
            )
            
            if result.get('error'):
                print(f"❌ Error: {result['error']}")
                return 1
            
            print()
            print(f"🔍 Query: '{args.query}'")
            if args.domain:
                print(f"📁 Domain: {args.domain}")
            else:
                print(f"📁 Auto-detected: {result.get('domain', 'unknown')}")
            
            if result.get('expanded_queries'):
                expanded = result['expanded_queries'][1:3]  # Show first 2 expansions
                if expanded:
                    print(f"🔄 Synonyms: {', '.join(expanded)}")
            
            print(f"✅ Found {result.get('total_matches', 0)} matches")
            print_results(result.get('results', []), args.format)
    
    except KeyboardInterrupt:
        print("\n⚠️ Search cancelled")
        return 130
    except Exception as e:
        print(f"❌ Error: {e}")
        return 1
    
    return 0


if __name__ == '__main__':
    sys.exit(main())
