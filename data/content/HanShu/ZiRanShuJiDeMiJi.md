## 例 2

证明 $|\mathcal P(\mathbb N)|=\aleph$。

## 证明

对 $S\subseteq\mathbb N$，在十进制小数 $0.x_0x_1\ldots$ 中，当 $i\in S$ 时取 $x_i=1$，否则取 $0$。这给出从 $\mathcal P(\mathbb N)$ 到 $[0,1)$ 的单射。

反过来，把 $x\in[0,1)$ 写成二进制小数 $0.x_0x_1\ldots$，有两种表示时取末尾全为 $0$ 的一种。令 $g(x)=\{i\mid x_i=1\}$，便得到另一个方向的单射。由双向单射定理即得结论。
