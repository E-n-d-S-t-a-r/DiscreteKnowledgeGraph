## 例 7（麦卡锡 91 函数）

设 $f:\mathbb N\to\mathbb N$，已知
$$
f(x)=\begin{cases}x-10,&x>100,\\f(f(x+11)),&0\le x\le100.\end{cases}
$$
由 $f(100)=f(101)=91$，逐步向下计算得 $0\le x\le100$ 时 $f(x)=91$。

## 例 8（阿克曼函数）

$$
f(m,n)=\begin{cases}n+1,&m=0,\\f(m-1,1),&m>0,\ n=0,\\f(m-1,f(m,n-1)),&m,n>0.\end{cases}
$$
用归纳法可得 $f(1,n)=n+2$，进而 $f(2,n)=2n+3$。
