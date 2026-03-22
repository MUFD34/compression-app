import streamlit as st
import math
import heapq
from collections import Counter
import matplotlib.pyplot as plt

# =====================
# CONFIG
# =====================
st.set_page_config(
    page_title="Compression App",
    page_icon="📦",
    layout="centered"
)

# =====================
# FUNCTIONS
# =====================
def get_probabilities(message):
    freq = {}
    total = len(message)
    for ch in message:
        freq[ch] = freq.get(ch, 0) + 1
    return {ch: freq[ch]/total for ch in sorted(freq)}

def get_cumulative_probs(probs):
    cumulative = {}
    total = 0.0
    for ch, p in probs.items():
        cumulative[ch] = (total, total + p)
        total += p
    return cumulative

def arithmetic_encode(message, probs):
    low, high = 0.0, 1.0
    cumulative = get_cumulative_probs(probs)

    steps = []

    for symbol in message:
        range_ = high - low
        sym_low, sym_high = cumulative[symbol]

        new_low = low + range_ * sym_low
        new_high = low + range_ * sym_high

        steps.append((symbol, new_low, new_high))

        low, high = new_low, new_high

    code = (low + high) / 2
    return code, low, high, steps

# =====================
# HUFFMAN
# =====================
class Node:
    def __init__(self, char, freq):
        self.char = char
        self.freq = freq
        self.left = None
        self.right = None
    def __lt__(self, other):
        return self.freq < other.freq

def build_huffman_tree(message):
    freq = Counter(message)
    heap = [Node(ch, f) for ch, f in freq.items()]
    heapq.heapify(heap)

    while len(heap) > 1:
        left = heapq.heappop(heap)
        right = heapq.heappop(heap)
        merged = Node(None, left.freq + right.freq)
        merged.left = left
        merged.right = right
        heapq.heappush(heap, merged)

    return heap[0], freq

def generate_codes(node, prefix="", codebook=None):
    if codebook is None:
        codebook = {}

    if node.char is not None:
        codebook[node.char] = prefix
        return codebook

    generate_codes(node.left, prefix + "0", codebook)
    generate_codes(node.right, prefix + "1", codebook)
    return codebook

def huffman_encode(message, codebook):
    return "".join(codebook[ch] for ch in message)

# =====================
# PLOT FUNCTION
# =====================
def plot_intervals(steps):
    fig, ax = plt.subplots()

    for i, (sym, l, h) in enumerate(steps):
        ax.plot([l, h], [i, i], marker='o', linewidth=2)

    ax.set_title("Interval Visualization")
    ax.set_xlabel("Range [0,1]")
    ax.set_ylabel("Steps")

    ax.grid(alpha=0.3)
    ax.spines[['top', 'right']].set_visible(False)

    return fig

# =====================
# UI
# =====================
st.title("📦 Compression App")
st.caption("Arithmetic Coding vs Huffman Coding")

text = st.text_input("Masukkan string", "bccbb")

if st.button("Proses"):

    probs = get_probabilities(text)

    # =====================
    # RESULT (TOP SUMMARY)
    # =====================
    code, low, high, steps = arithmetic_encode(text, probs)

    tree, freq = build_huffman_tree(text)
    codebook = generate_codes(tree)
    encoded = huffman_encode(text, codebook)

    interval_size = high - low
    bits = -math.log2(interval_size)

    st.subheader("📊 Hasil Utama")

    col1, col2 = st.columns(2)

    with col1:
        st.metric("Arithmetic (bit)", f"{bits:.3f}")

    with col2:
        st.metric("Huffman (bit)", len(encoded))

    if bits < len(encoded):
        st.success("Arithmetic lebih efisien")
    else:
        st.info("Huffman lebih efisien")

    # =====================
    # DETAIL (EXPANDER)
    # =====================
    with st.expander("📈 Detail Arithmetic"):
        st.write(f"Interval: [{low:.6f}, {high:.6f}]")
        st.write(f"Kode: {code:.6f}")

        st.write("Langkah:")
        for i, (sym, l, h) in enumerate(steps, 1):
            st.write(f"{i}. '{sym}' → [{l:.6f}, {h:.6f}]")

    with st.expander("🌳 Detail Huffman"):
        st.write("Kode:", codebook)
        st.write("Encoded:", encoded)

    # =====================
    # GRAPH
    # =====================
    st.subheader("📉 Visualisasi Interval")
    fig = plot_intervals(steps)
    st.pyplot(fig)

# Signature
st.markdown("---")
st.markdown(
    """
    <div style='text-align: center; font-size: 14px; color: #888;'>
        Made with ❤️ by <b>Muhammad Taqi Mufid</b><br>
        <i>Data Compression Project</i>
    </div>
    """,
    unsafe_allow_html=True
)