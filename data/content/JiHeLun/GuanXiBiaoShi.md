## 关系矩阵

设 $A=\{a_1,\ldots,a_m\}$，$B=\{b_1,\ldots,b_n\}$。$A$ 到 $B$ 的二元关系 $R$ 可用 $m$ 行 $n$ 列矩阵 $M_R=(r_{ij})$ 表示。
$$
r_{ij}=\begin{cases}1,&\langle a_i,b_j\rangle\in R,\\0,&\langle a_i,b_j\rangle\notin R.\end{cases}
$$

## 关系图

用结点表示元素。每当 $\langle a,b\rangle\in R$ 时，从 $a$ 向 $b$ 画一条有向边。当两个分量相同时，画一条自回路。

## 例 4

设 $A=\{1,2,4,7,8\},B=\{2,3,5,7\}$，对 $a\in A,b\in B$，当且仅当 $5$ 整除 $a+b$ 时有 $aRb$。按给出的次序排列各行、列，得

$$
M_R=\begin{pmatrix}0&0&0&0\\0&1&0&0\\0&0&0&0\\0&1&0&0\\1&0&0&1\end{pmatrix}.
$$

关系图的四条边是 $2\to3,7\to3,8\to2,8\to7$。
