from src.chunking import compute_similarity
from src.embeddings import MockEmbedder, OpenAIEmbedder, LocalEmbedder


def main() -> None:
    # sentence_a = input("Nhap cau 1: ").strip()
    # sentence_b = input("Nhap cau 2: ").strip()
    sentence_a = "con chó"
    sentence_b = "con cún"

    if not sentence_a or not sentence_b:
        print("Vui long nhap day du 2 cau.")
        return

    embedder = LocalEmbedder()
    vector_a = embedder(sentence_a)
    vector_b = embedder(sentence_b)

    score = compute_similarity(vector_a, vector_b)

    print("\n=== KET QUA ===")
    print(f"Cau 1: {sentence_a}")
    print(f"Cau 2: {sentence_b}")
    print(f"Cosine similarity: {score:.4f}")

    if score > 0.8:
        print("=> Hai cau rat giong nhau.")
    elif score > 0.5:
        print("=> Hai cau kha tuong dong.")
    elif score > 0.2:
        print("=> Hai cau co mot it lien quan.")
    else:
        print("=> Hai cau khac nhau kha nhieu.")


if __name__ == "__main__":
    main()
