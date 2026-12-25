## 定义 4.1.1

设 $X$ 和 $Y$ 是集合，$f$ 是从 $X$ 到 $Y$ 上的二元关系，如果对于每一个 $x\in X$ 都有唯一的 $y\in Y$，使得 $\langle x,y\rangle\in f$，则称 $f$ 为从 $X$ 到 $Y$ 的函数，记为 $f:X\to Y$。

## 形式化定义

$$
\forall x\in X\;\exists y\in Y\;\bigl(\langle x,y\rangle\in f\land\forall z\in Y\,(\langle x,z\rangle\in f\to y=z)\bigr).
$$
函数又称做映射或变换。其定义域为整个前域 $X$，且每个元素的像唯一。
