## 定义

设 $f:X\to Y$，$g:Y\to Z$。先用 $f$ 将 $x$ 映到 $Y$，再把所得的像交给 $g$，就得到复合函数 $g\diamond f:X\to Z$。

$$
(g\diamond f)(x)=g(f(x))
$$

## 例子

取 $f,g$ 都是整数集到自身的函数，且 $f(x)=x+1$，$g(x)=2x$。

- 先加一再乘二，得到 $(g\diamond f)(x)=2x+2$。
- 先乘二再加一，得到 $(f\diamond g)(x)=2x+1$。

## 运算性质

复合一般不满足交换律。若 $h:Z\to W$，则复合满足结合律。

$$
h\diamond(g\diamond f)=(h\diamond g)\diamond f
$$
