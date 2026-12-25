## 例 3

由 $\forall x(C(x)\to(W(x)\land R(x)))$ 和 $\exists x(C(x)\land Q(x))$ 推出 $\exists x(Q(x)\land R(x))$。

## 证明

对第二个前提用 ES 得 $C(a)\land Q(a)$。对第一个前提用 US 得 $C(a)\to(W(a)\land R(a))$。由 $C(a)$ 推出 $W(a)\land R(a)$。取出 $R(a)$，与 $Q(a)$ 合取得 $Q(a)\land R(a)$，再用 EG 即得结论。

## 错误推理辨析

若把此处的 $a$ 当作任意个体而作全称推广，就忽略了它是从第二个前提指定出来的，因而不能推出全称结论。
