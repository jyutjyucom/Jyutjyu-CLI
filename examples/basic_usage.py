#!/usr/bin/env python3
"""Example usage of jyutjyu-cli as a library."""

from jyutjyu_cli import JyutjyuClient, ClientConfig


def main():
    client = JyutjyuClient()

    print("=== Search for 你好 ===")
    results = client.search("你好", limit=3)
    for r in results.results:
        entry = r.entry
        print(f"\n{entry.headword.display} [{entry.phonetic.jyutping[0]}]")
        print(f"  Source: {entry.source_book}")
        if entry.senses:
            print(f"  Definition: {entry.senses[0].definition[:50]}...")

    print("\n=== List Dictionaries ===")
    for d in client.get_dictionaries():
        print(f"  {d.id}: {d.entries_count:,} entries")

    print("\n=== Random Entries ===")
    for entry in client.get_random(count=2):
        print(f"\n{entry.headword.display} [{entry.phonetic.jyutping[0]}]")
        if entry.senses:
            print(f"  {entry.senses[0].definition[:60]}")


if __name__ == "__main__":
    main()