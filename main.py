# main.py
from docubot import DocuBot

def run_sample_queries(bot):
    """Run a set of built-in sample queries (retrieval only)."""
    queries = [
        "Where is auth token generated?",
        "How to reset database?",
        "Explain user endpoint errors"
    ]
    for q in queries:
        print("\n" + "="*70)
        print(f"Question: {q}\n")
        result = bot.query(q)
        print(result)
        print("="*70 + "\n")

def run_rag_queries(bot):
    """Run RAG queries for sample questions."""
    queries = [
        "Where is auth token generated?",
        "How to reset database?",
        "Explain user endpoint errors"
    ]
    for q in queries:
        print("\n" + "="*70)
        print(f"Question (RAG): {q}\n")
        result = bot.rag_query(q)
        print(result)
        print("="*70 + "\n")

def run_naive_queries(bot):
    """Run naive LLM queries for sample questions."""
    queries = [
        "Where is auth token generated?",
        "How to reset database?",
        "Explain user endpoint errors"
    ]
    for q in queries:
        print("\n" + "="*70)
        print(f"Question (Naive LLM): {q}\n")
        result = bot.naive_query(q)
        print(result)
        print("="*70 + "\n")

def main():
    print("Initializing DocuBot...")
    bot = DocuBot(docs_folder="docs")

    while True:
        print("\nChoose a mode:")
        print("  1) Naive LLM over full docs")
        print("  2) Retrieval only")
        print("  3) RAG (retrieval + LLM)")
        print("  q) Quit")
        choice = input("Enter choice: ").strip().lower()

        if choice == "q":
            print("\nExiting DocuBot. Goodbye!")
            break

        elif choice == "2":
            query = input(
                "\nPress Enter to run built-in sample queries,\n"
                "or type a single custom query: "
            ).strip()
            print("\n" + "="*70)
            if not query:
                run_sample_queries(bot)
            else:
                print(f"Running retrieval only mode on custom query:\n")
                print(f"Question: {query}\n")
                result = bot.query(query)
                print(result)
                print("="*70 + "\n")

        elif choice == "1":
            query = input(
                "\nPress Enter to run built-in sample queries,\n"
                "or type a single custom query: "
            ).strip()
            print("\n" + "="*70)
            if not query:
                run_naive_queries(bot)
            else:
                print(f"Running Naive LLM mode on custom query:\n")
                print(f"Question: {query}\n")
                result = bot.naive_query(query)
                print(result)
                print("="*70 + "\n")

        elif choice == "3":
            query = input(
                "\nPress Enter to run built-in sample queries,\n"
                "or type a single custom query: "
            ).strip()
            print("\n" + "="*70)
            if not query:
                run_rag_queries(bot)
            else:
                print(f"Running RAG mode on custom query:\n")
                print(f"Question: {query}\n")
                result = bot.rag_query(query)
                print(result)
                print("="*70 + "\n")

        else:
            print("\nInvalid choice. Please select 1, 2, 3, or q.\n")

if __name__ == "__main__":
    main()