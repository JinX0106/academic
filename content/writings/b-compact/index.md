---
id: b-compact
title: The Budget Set is Compact
summary: A derivation that is missing in the textbook
type: note
sections:
  - writings
tags:
  - derivation
  - mathematics
date: 2026-12-31
updated: ""
lang: en
translation_key: ""
draft: false
example: false
view: article
backlinks: page
files_expanded: false
download_bundle: false
pdf: ""
files: []
series: ""
course: ""
event: ""
authors: []
source: ""
license: ""
aliases: []
bibliography: []
exclude: []
---

> This is a derivation explaining why the budget set is compact. Refer to page 21 for Jehle and Reny's *Advanced Microeconomic Theory*. 
> 
> We use the notations from the textbook.

The budget set is defined as
$$
B = \{ \boldsymbol{x} \,\vert\, \boldsymbol{x}\in \mathbb{R}_{+}^{n}, \boldsymbol{p}\cdot \boldsymbol{x}\leqslant  y\}.
$$

1. Show that $B$ is bounded:

Assume $y\geqslant 0$ and $p_{i}> 0$ for every good.
$$
0\leqslant  p_{i} x_{i}\leqslant \sum_{j=1}^{N} p_{j}x_{j}\leqslant  y \implies 0\leqslant  x_{i}\leqslant  \frac{y}{p_{i}}\leqslant  M
$$
where
$$
M = \max_{1\leqslant  i\leqslant  N} \frac{y}{p_{i}}.
$$

2. Show that $B$ is closed:

Take any sequence $\boldsymbol{x}_{n} \in B$ that converges to $\boldsymbol{\bar{x}} \in \mathbb{R}^{n}_{+}$. Since convergence in $\mathbb{R}^{n}_{+}$ implies coordinate-wise convergence,
$$
\bar{x}_{i} = \lim_{ n \to \infty }x_{n,i}\geqslant  0, \forall i.
$$
Because a finite linear combination commutes with limits,
$$
\sum_{i=1}^{N} p_{i}\bar{x}_{i} =  \lim_{ n \to \infty } \sum_{i=1}^{N} p_{i}x_{n,i}\leqslant y.
$$
Thus $\boldsymbol{\bar{x}}\in B$. Every convergence sequence in $B$ has its limit in $B$, so $B$ is closed.

Since $B$ is a closed and bounded subset of $\mathbb{R}^{N}$, the Heine–Borel theorem implies that $B$ is compact.$\blacksquare$

