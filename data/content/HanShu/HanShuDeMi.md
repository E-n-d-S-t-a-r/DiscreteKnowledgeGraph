## 先后次序

三个函数依次可以复合时，结合律允许改变括号的位置。

$$
h\diamond(g\diamond f)=(h\diamond g)\diamond f
$$

任取输入 $x$，两边的结果都是 $h(g(f(x)))$。恒等函数满足 $I_Y\diamond f=f=f\diamond I_X$，其中 $f:X\to Y$。

## 函数的幂

对于 $f:X\to X$，定义 $f^0=I_X$，$f^{n+1}=f\diamond f^n$。若 $f(x)=x+3$，则 $f^2(x)=x+6$。这里的平方表示连续应用两次，和数值的平方 $(x+3)^2$ 含义不同。
