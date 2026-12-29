---
id: demo-preferences
title: "Demonstration: incomplete preferences"
type: note
sections: [writings]
tags: [decision-theory, incomplete-preferences]
date: 2026-12-28
lang: en
example: true
draft: true
summary: "A labeled demonstration of mathematics, Wikilinks, and TikZ."
---

This demonstration links to [[demo-undergraduate-thesis]] and [[demo-signals]].
These are interface fixtures, not actual research results.

## A partial order

For two vectors, write $x \succeq y$ when $x_i\geq y_i$ for every coordinate.

$$
x \succeq y \quad\Longleftrightarrow\quad \forall i,\; x_i\geq y_i.
$$

```{.tikz caption="An original diagram illustrating incomparable alternatives"}
\draw[->] (0,0) -- (4,0) node[right] {$x_1$};
\draw[->] (0,0) -- (0,3) node[above] {$x_2$};
\fill (1,2) circle (2pt) node[above] {$A$};
\fill (3,1) circle (2pt) node[above] {$B$};
\fill (3,2.5) circle (2pt) node[above] {$C$};
```

## Further exploration

The companion resource includes a transcript, a small CSV, and individual downloads.
