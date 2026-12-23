# 基本等价律

## 概念与条件

交换律和结合律允许调整同类运算的顺序与分组。幂等律消去重复项，分配律展开或提取公因子，吸收律消去冗余条件。

$$
P\lor(P\land Q)\equiv P,\quad P\land(P\lor Q)\equiv P
$$

## 示例与推导

化简 $(P\land Q)\lor(P\land\neg Q)$。提取 $P$ 得 $P\land(Q\lor\neg Q)$，由排中律化为 $P\land\top$，结果为 $P$。

## 辨析

逻辑中两种分配律都成立，例如 $P\lor(Q\land R)\equiv(P\lor Q)\land(P\lor R)$。

## 知识来源

武波等《离散数学》（第2版，西安电子科技大学出版社，2013年）第1章 1.3，书内第14–15页。
