---
id: amt-2-4-choice-under-uncertainty
title: §2.4 Choice Under Uncertainty
summary: ""
type: reading-note
sections:
  - notebook
  - writings
tags:
  - decision-theory
  - expected-utility
date: 2026-10-24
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
series: Advanced Microeconomic Theory
chapter: Chapter 2
course: ""
event: ""
authors: []
source: ""
license: ""
aliases: []
bibliography: []
exclude: []
---

# Preferences

In choice under uncertainty, consumers choose **gambles** rather than consumption bundles.

Consider a finite set of outcomes
$$
A=\{ a_{1},a_{2},\dots,a_{n} \}
$$
The $a_{i}$'s might be consumption bundles, amounts of money, or anything at all.

A **simple gamble** assigns a probability $p_{i}$, to each of the outcomes $a_{i}$ in $A$. By the properties of probability, $p_{i}\geqslant 0$ and $\sum_{i=1}^{n}p_{i}=1$. We denote simple gamble as $(p_{1}\circ a_{1},\dots,p_{n}\circ a_{n})$. We define the set of simple gambles as the following.

**Definition. Simple Gambles**
Let $A=\{ a_{1},\dots,a_{n} \}$ be the set of outcomes. Then $G_{s}$, the set of simple gambles (on $A$), is given by
$$
G_{s}\equiv \left\{  (p_{1}\circ a_{1},\dots,p_{n}\circ a_{n})\,\vert\, p_{i}\geqslant  0,\sum_{i=1}^{n} p_{i}=1  \right\}.
$$

When one or more of the $p_{i}$'s is zero, we shall drop those components from the expression when it is convenient. For example, the simple gamble $(\alpha\circ a_{1},0\circ a_{2},\dots,0\circ a_{n-1},(1-\alpha)\circ a_{n})$ can be written as $(\alpha\circ a_{1},(1-\alpha)\circ a_{n})$. Note that $A\subset G_{s}$ because for each $i$, $(1\circ a_{i})$, the gamble yields $a_{i}$ with probability one, is in $G_{s}$. We use $a_{i}$ instead of $(1\circ a_{i})$ to denote this gamble.

**Compound gambles** are gambles whose prizes are themselves gambles.
## Axioms of Choice Under Uncertainty

**Axiom 1 (Completeness).** For any two gambles, $g$ and $g'$ in $G$, either $g\succsim g'$ or $g'\succsim g$.

**Axiom 2 (Transitivity).** For any three gambles, $g,g',g''$ in $G$, if $g\succsim g'$ and $g'\succsim g''$, then $g\succsim g''$.

Because each $a_{i}$ in $A$ denotes a degenerated gamble, Axioms G1 and G2 imply that the finitely many elements of $A$ are ordered by $\succsim$. Assume WLOG, $a_{1}\succsim a_{2}\succsim \dots\succsim a_{n}$.

It is plausible that no gamble is better than the giving $a_{1}$ with certainty, and no gamble is worse than that giving $a_{n}$ with certainty. So for any gamble $g$, it seems plausible that $(\alpha\circ a_{1},(1-\alpha)\circ a_{n})\succsim g$ when $\alpha=1$, and $g\succsim (\alpha\circ a_{1},(1-\alpha)\circ a_{n})$ when $\alpha=0$. So if indifference does not hold at either extreme, then it must hold for some intermediate value of $\alpha$.

**Axiom 3 (Continuity).** For any gamble $g$ in $G$, there is some probability, $\alpha \in[0,1]$, such that $g\sim (\alpha\circ a_{1},(1-\alpha)\circ a_{n})$.

The idea follows is that if two simple gambles each potentially yield only the best and worst outcomes, then that which yields the best outcome with the higher probability is preferred.

**Axiom 4 (Monotonicity).** For all probabilities $\alpha,\beta \in[0,1]$,
$$
(\alpha\circ a_{1},(1-\alpha)\circ a_{n})\succsim (\beta\circ a_{1},(1-\beta)\circ a_{n})
$$
if and only if $\alpha\geqslant \beta$.

This rules out $a_{1}\sim a_{n}$.
*Proof.* For the purpose of contradiction, suppose $a_{1}\sim a_{n}$. Then for all $\alpha,\beta \in[0,1]$
$$
a_{1}\sim(\alpha\circ a_{1},(1-\alpha)\circ a_{n})\sim(\beta\circ a_{1},(1-\beta)\circ a_{n}) \sim a_{n}
$$
Pick $\alpha=0,\beta=1$, since Monotonicity holds,
$$
(0\circ a_{1},1\circ a_{n})\sim(1\circ a_{1},0\circ a_{n}) \implies(0\circ a_{1},1\circ a_{n})\succsim(1\circ a_{1},0\circ a_{n}) \implies 0\geqslant  1 \Rightarrow\Leftarrow
$$
$\blacksquare$

> [!NOTE]- For a given gamble $g \in G$, prove that the indifference probability is unique.
> *Proof.* Consider a gamble $g \in G$, by G3, we have $\alpha,\beta \in[0,1]$ such that
>$$
g\sim(\alpha\circ a_{1},(1-\alpha)\circ a_{n})
>$$
>and
>$$
g\sim (\beta\circ a_{1}\circ (1-\beta)\circ a_{n}).
>$$
>Since $g\sim g \implies g\succsim g$, by G4,
>$$
(\alpha\circ a_{1},(1-\alpha)\circ a_{n})\succsim (\beta\circ a_{1}\circ (1-\beta)\circ a_{n}) \implies \alpha\geqslant  \beta
>$$
>and
>$$
(\beta\circ a_{1}\circ (1-\beta)\circ a_{n})\succsim (\alpha\circ a_{1}\circ (1-\alpha)\circ a_{n}) \implies \beta\geqslant \alpha,
>$$
>so $\alpha=\beta$. The indifference probability is unique. $\blacksquare$

Next, we consider the decision maker is indifferent between one gamble and another if he is indifferent between their realisations, and their realisations occur with the same probabilities.

**Axiom 5 (Substitution).** If $g=(p_{1}\circ g^{1},\dots,p_{k}\circ g^{k})$, and $h=(p_{1}\circ h^{1},\dots,p_{k}\circ h^{k})$ are in $G$, and if $h^{i}\sim g^{i}$ for every $i$, then $h\sim g$.

Together with G1, Axiom 5 implies that when the agent is indifferent between two gambles, then he must be indifferent between all convex combinations of them. That is, if $g\sim h$, then because by G1, $g\sim g$, Axiom 5 implies
$$
g=(\alpha\circ g,(1-\alpha)\circ g)\sim (\alpha\circ g,(1-\alpha)\circ h)
$$

Our final axiom states that when considering a particular gamble, the decision maker cares only about the effective probabilities that gamble assigns to each outcome in $A$.

Consider $A=\{ a_{1},a_{2} \}$. For a compound gamble yielding outcome $a_{1}$ with probability $\alpha$, and yielding a lottery ticket with probability $(1-\alpha)$, where the lottery ticket is a simple gamble yielding $a_{1}$ with probability $\beta$ and outcome $a_{2}$ with $(1-\beta)$. Taken all together, the effective probability for $a_{1}$ is $\alpha+(1-\alpha)\beta$, similarly, the effective probability for $a_{2}$ is $(1-\alpha)(1-\beta)$. So if the decision maker cares only about the effective probabilities, then the decision maker is indifferent between the compound gamble and the simple gamble $(\alpha+(1-\alpha)\beta\circ a_{1},(1-\alpha)(1-\beta)\circ a_{2})$ that it induces.

For any gamble $g \in G$, if $p_{i}$ denotes the effective probability assigned to $a_{i}$ by $g$, then we say that $g$ **induces the simple gamble** $(p_{1}\circ a_{1},\dots,p_{n}\circ a_{n}) \in G_{s}$. We emphasis that every $g \in G$ induces a *unique* simple gamble. Our final axiom is then

**Axiom 6 (Reduction to Simple Gambles).** For any gamble $g \in G$, if $(p_{1}\circ a_{1},\dots,p_{n}\circ a_{n})$ is the simple gamble induced by $g$, then $(p_{1}\circ a_{1},\dots,p_{n}\circ a_{n})\sim g$.

Note that by G6 (and transitivity G2), an individual's preferences over all gambles - compound or otherwise - are completely determined by his preferences over simple gamble.

# Von Neumann-Morgenstern Utility

We ask, given those axioms, whether we can represent such preferences with a continuous, real-valued function. We will show that not only can we obtain a continuous utility function representing $\succsim$ on $G$, we can obtain one that is linear in the effective probabilities on the outcomes.

Suppose that $u:G\to \mathbb{R}$ is a utility function representing $\succsim$ on $G$, that is, for all $g,g' \in G$, $g\succsim g'\iff u(g)\geqslant u(g')$. So, for every $g \in G$, $u(g)$ denotes the utility number assigned to the gamble $g$. In particular, for every $i$, $u$ assigns the number $u(a_{i})$ to the degenerated gamble $(1\circ a_{i})$, in which the outcome $a_{i}$ occurs with certainty. We will refer to $u(a_{i})$ as simply the utility of the outcome $a_{i}$.

## Expected Utility Property

**Definition. Expected Utility Property**
The utility function $u:G\to \mathbb{R}$ has the *expected utility property* if, for every $g \in G$,
$$
u(g)=\sum_{i=1}^{n} p_{i}u(a_{i}),
$$
where $(p_{1}\circ a_{1},\dots,p_{n}\circ a_{n})$ is the simple gamble induced by $g$.

$u$ has expected utility property $\iff$ $u$ assigns to each gamble $g$ the expected value of the utilities that might result, where each utility that might result ($u(a_{i})$) is assigned its effective probability $\iff$ the effective probability that $g$ yields utility $u(a_{i})$ is the effective probability that it yields outcome $a_{i}$, namely, $p_{i}$.

Note, if $u$ has the expected utility property, and if $g_{s}=(p_{1}\circ a_{1},\dots,p_{n}\circ a_{n})$ is a simple gamble, then because the simple gamble induced by $g_{s}$ is $g_{s}$ itself, we must have
$$
u(p_{1}\circ a_{1},\dots,p_{n}\circ a_{n})=\sum_{i=1}^{n} p_{i}u(a_{i})\quad \forall\text{ probability vectors }(p_{1},\dots,p_{n})
$$
Consequently, the function $u$ is completely determined on all of $G$ by the values it assumes on the finite set of outcomes, $A$.

**Expected utility maximizer**: If an individual's preferences are represented by a utility function with the expected utility property, and if that person always chooses his most preferred alternative available, then that individual will always chooses one gamble over another if and only if the expected utility of the one exceeds that of the other.

## Von Neumann-Morgenstern Utility

**von Neumann-Morgenstern (VNM) Utility Functions**: Utility functions possessing the expected utility property.

**Theorem (Existence of a VNM utility Function on $G$).**
Let preferences $\succsim$ over gambles in $G$ satisfies axioms G1 to G6. Then there exists a utility function $u:G\to \mathbb{R}$ representing $\succsim$ on $G$, such that $u$ has the expected utility property.

*Proof.* Consider an arbitrary gamble, $g \in G$. Define $u(g)$ to be the number satisfying
$$
g\sim(u(g)\circ a_{1},(1-u(g))\circ a_{n}).
$$
By G3, such a number must exists and is unique. This then defines a real-valued function, $u$, on $G$ where $u(g) \in[0,1]$ for all $g$. We also have to show that $u$ represents $\succsim$, and it has the expected utility property.

Let $g,g' \in G$ be arbitrary gambles. We claim that the following equivalence hold
$$
g\succsim g'\tag{P.1}
$$
if and only if
$$
(u(g)\circ a_{1},(1-u(g))\circ a_{n})\succsim (u(g')\circ a_{1},(1-u(g'))\circ a_{n})\tag{P.2}
$$
if and only if
$$
u(g)\geqslant u(g').\tag{P.3}
$$
Note that $(P.1)$ iff $(P.2)$ because $\succsim$ is transitive, and $g\sim(u(g)\circ a_{1},(1-u(g))\circ a_{n})$, and $g'\sim(u(g')\circ a_{1},(1-u(g'))\circ a_{n})$, by definition of $u$. Also, $(P.2)$ iff $(P.3)$ follows directly from monotonicity G4. Consequently, $g\succsim g'$ iff $u(g)\geqslant u(g')$, so that $u$ represents $\succsim$ on $G$.

To complete the proof, show that $u$ has the expected utility property. Let $g \in G$ be an arbitrary gamble, and let $g_{s}\equiv (p_{1}\circ a_{1},\dots,p_{n}\circ a_{n}) \in G_{s}$ be the simple gamble it induces. We must show
$$
u(g)=\sum_{i=1}^{n}p_{i}u(a_{i}). 
$$
Because by G6, $g\sim g_{s}$, and because $u$ represents $\succsim$, we must have $u(g)=u(g_{s})$. It therefore suffices to show that
$$
u(g_{s})=\sum_{i=1}^{n} p_{i}u(a_{i}).\tag{P.4}
$$
Now, for each $i=1,2,\dots,n$, by definition, $u(a_{i})$ satisfies
$$
a_{i}\sim (u(a_{i})\circ a_{1},(1-u(a_{i}))\circ a_{n}).\tag{P.5}
$$
Let $q^{i}$ denote the simple gamble on the right in $(P.5)$. That is, $q^{i}\equiv (u(a_{i})\circ a_{1},(1-u(a_{i}))\circ a_{n})$ for every $i=1,\dots,n$. Consequently, $q^{i}\sim a_{i}$ for every $i$, so that by substitution axiom, G5,
$$
g'\equiv(p_{1}\circ q^{1},\dots,p_{n}\circ q^{n})\sim(p_{1}\circ a_{1},\dots,p_{n}\circ a_{n})=g_{s}.\tag{P.6}
$$
We now derive the simple gamble induced by $g'$. Note that because each $q^{i}$ can result only in one of the two outcomes $a_{1}$ or $a_{n}$, $g'$ must result only in one of those two outcomes as well. The effective probability that $g'$ assigns to $a_{1}$ is for any $i$, $q^{i}$ occurs (with probability $p_{i}$) and $a_{1}$ is the result of gamble $q^{i}$ (with probability $u(a_{i})$). Thus, for each $i$, there is a probability $p_{i}u(a_{i})$ that $a_{1}$ will result. Since the occurrences of the $q^{i}$'s are mutually exclusive, the effective probability that $a_{1}$ results is the sum $\sum_{i=1}^{n}p_{i}u(a_{i})$. Similarly, the effective probability of $a_{n}$ is $\sum_{i=1}^{n}p_{i}(1-u(a_{i}))$, which equals $1-\sum p_{i}u(a_{i})$. Therefore, the simple gamble induced by $g'$ is
$$
g'_{s}\equiv \left( \left( \sum_{i=1}^{n} p_{i}u(a_{i}) \right)\circ a_{1},\left( 1-\sum_{i=1}^{n} p_{i}u(a_{i}) \right)\circ a_{n} \right) .
$$
By the reduction axiom, G6, it must be the case that $g'\sim g'_{s}$. But the transitivity of $\sim$ together with $(P.6)$ then imply that
$$
g_{s}\sim\left( \left( \sum_{i=1}^{n} p_{i}u(a_{i}) \right)\circ a_{1},\left( 1-\sum_{i=1}^{n} p_{i}u(a_{i}) \right)\circ a_{n} \right)\tag{P.7}
$$
By definition, $u(g_{s})$ is the unique number satisfying
$$
g_{s}\sim(u(g_{s})\circ a_{1},(1-u(g_{s}))\circ a_{n}).\tag{P.8}
$$
Therefore, comparing $(P.7)$ and $(P.8)$ we conclude that
$$
u(g_{s})=\sum_{i=1}^{n} p_{i}u(a_{i}),
$$
as desired. $\blacksquare$

This theorem says this: if an individual's preferences over gambles satisfy Axiom G1 through G6, then there are utility numbers that can be assigned to the outcomes in $A$ so that the individual prefers one gamble over another iff the one has a higher expected utility than the other.

**Theorem. VNM Utility Functions are Unique up to Positive Affine Transformations.**
Suppose that the VNM utility function $u(\bullet)$ represents $\succsim$. Then the VNM utility function $v(\bullet)$, represents those same preferences if and only if for some scalar $\alpha$ and some scalar $\beta>0$,
$$
v(g)= \alpha+\beta u(g),
$$
for all gambles $g$.

*Proof.*
$(\implies)$ Suppose $v(g)=\alpha+\beta u(g)$, we show that $v(\bullet)$ represents the same preference $\succsim$ as $u(\bullet)$. Let $g,g' \in G$, for any $\alpha \in \mathbb{R}$ and $\beta >0$,
$$
g\succsim g' \iff u(g)\geqslant  u(g')\iff\beta u(g)\geqslant  \beta u(g')\iff\alpha+\beta u(g)\geqslant  \alpha+\beta u(g')\iff v(g)\geqslant  v(g'),
$$
since $g\succsim g' \iff v(g)\geqslant v(g')$, $v(\bullet)$ represents the same preference.

$(\impliedby)$ Let
$$
A=\{ a_{1},\dots,a_{n} \} \quad \text{and}\quad g\equiv(p_{1}\circ a_{1},\dots,p_{n}\circ a_{n}),
$$
where $a_{1}\succsim \dots\succsim a_{n}$, and $a_{1}\succ a_{n}$.

Because $u(\bullet)$ represents $\succsim$, we have $u(a_{1})\geqslant \dots\geqslant u(a_{i})\geqslant\dots \geqslant u(a_{n})$ and $u(a_{1})>u(a_{n})$. So for every $i=1,\dots,n$, there is a unique $\alpha_{i} \in[0,1]$ satisfies the convex combination
$$
u(a_{i})=\alpha_{i}u(a_{1})+(1-\alpha_{i})u(a_{n}).\tag{P.1}
$$
Note that $\alpha_{i}>0$ if and only if $a_{i}\succ a_{n}$.

Because $u(\bullet)$ has expected utility property,
$$
u(a_{i})=u(\alpha_{i}\circ a_{1},(1-\alpha_{i})\circ a_{n}),
$$
because $u(\bullet)$ represents $\succsim$, it means
$$
a_{i}\sim(\alpha_{i}\circ a_{1},(1-\alpha_{i})\circ a_{n}).\tag{P.2}
$$
Since $v(\bullet)$ represents the same preference,
$$
v(a_{i})=v(\alpha_{i}\circ a_{1},(1-\alpha_{i})\circ a_{n}).
$$
Because $v(\bullet)$ has the expected utility property,
$$
v(a_{i})=\alpha_{i}v(a_{1})+(1-\alpha_{i})v(a_{n}). \tag{P.3}
$$
Together, $(P.1)$ and $(P.3)$ imply that
$$
\frac{u(a_{1})-u(a_{i})}{u(a_{i})-u(a_{n})}=\frac{1-\alpha_{i}}{\alpha_{i}} = \frac{v(a_{1})-v(a_{i})}{v(a_{i})-v(a_{n})} \tag{P.4}
$$
for every $i=1,\dots,n$ such that $a_{1} \succ a_{n}$ (i.e., $\alpha_{i}>0$).

From $(P.4)$, we conclude that
$$
(u(a_{1})-u(a_{i}))(v(a_{i})-v(a_{n}))=(u(a_{i})-u(a_{n}))(v(a_{1})-v(a_{i}))\tag{P.5}
$$
whenever $a_{i}\succ a_{n}$. This holds even when $a_{i}\sim a_{n}$ because in that case, $u(a_{i})=u(a_{n})$ and $v(a_{i})=v(a_{n})$. Hence, $(P.5)$ holds for all $i=1,\dots,n$.

Rearrange $(P.5)$ can be expressed in the form
$$
v(a_{i})=\alpha+\beta u(a_{i}),\quad \forall i=1,\dots,n,\tag{P.6}
$$
where
$$
\alpha\equiv \frac{u(a_{1})v(a_{n})-v(a_{1})u(a_{n})}{u(a_{1})-u(a_{n})}\quad \text{and}\quad\beta\equiv \frac{v(a_{1})-v(a_{n})}{u(a_{1})-u(a_{n})}.
$$
Notice that both $\alpha$ and $\beta$ are constants (independent of $i$), and that $\beta$ is strictly positive.

So for any gamble $g$, if $(p_{1}\circ a_{1},\dots,p_{n}\circ a_{n})$ is the simple gamble induced by $g$, then
$$
\begin{align}
v(g) & =\sum_{i=1}^{n} p_{i}v(a_{i}) \\
 & = \sum_{i=1}^{n} p_{i}(\alpha+\beta u(a_{i})) \\
 & = \alpha+\beta \sum_{i=1}^{n} p_{i}u(a_{i}) \\
 & = \alpha+\beta u(g),
\end{align}
$$
where the first and last equality hold because $v(\bullet)$ and $u(\bullet)$ have the expected utility property. $\blacksquare$
