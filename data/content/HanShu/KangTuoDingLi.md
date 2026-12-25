## 定理 4.6.6（康托尔定理）

设 $M$ 是一集合，则 $|M|<|\mathcal P(M)|$。

## 证明

令 $f(a)=\{a\}$，则 $f:M\to\mathcal P(M)$ 为单射。再设 $g:M\to\mathcal P(M)$ 为任意函数，令
$$
S=\{x\in M\mid x\notin g(x)\}.
$$
若 $g$ 为满射，则存在 $m\in M$ 使 $g(m)=S$。由 $S$ 的定义得 $m\in S$ 当且仅当 $m\notin S$，矛盾。故不存在这样的满射，结论成立。
