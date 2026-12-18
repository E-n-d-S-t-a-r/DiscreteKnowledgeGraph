# 条件式与双条件式消去

## 概念与条件

条件式只排除前真后假。双条件可写成双向条件，也可按两端同真、同假分别列项。

$$
P\to Q\equiv\neg P\lor Q,\quad P\leftrightarrow Q\equiv(P\land Q)\lor(\neg P\land\neg Q)
$$

## 示例与推导

消去 $(P\to Q)\to R$ 中的箭头。先得 $\neg(\neg P\lor Q)\lor R$，再用德摩根律化为 $(P\land\neg Q)\lor R$。

## 辨析

外层条件的前件是整个内层条件式，取否定时必须先保留括号。

## 知识来源

武波等《离散数学》（第2版，西安电子科技大学出版社，2013年）第1章 1.3，书内第14–16页。
