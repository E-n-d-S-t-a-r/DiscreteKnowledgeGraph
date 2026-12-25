## 定理 3.3.2（容斥原理）

设 $A_1,\ldots,A_n$ 是有限集合，则
$$
\left|\bigcup_{i=1}^{n}A_i\right|=\sum_{k=1}^{n}(-1)^{k-1}\sum_{1\le i_1<\cdots<i_k\le n}|A_{i_1}\cap\cdots\cap A_{i_k}|.
$$

## 证明

设某元素恰好属于其中的 $r$ 个集合。右端计入这个元素的次数为 $\binom r1-\binom r2+\cdots+(-1)^{r-1}\binom rr=1$，因为 $(1-1)^r=0$。所以并集中的每个元素恰好计数一次。
