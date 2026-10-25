# 3D closed-loop feedback linearization and approved chart homotopy

This is the mathematical contract for `feedback_linearization_3d.py`. The course-source locations were not readable locally; the scene is an internally consistent relative-degree-three extension, not a verified course transcription.

## Plant and feedback-linearizing coordinates

For $x\in\mathbb R^3$, $y=x_1$:

$$\dot x_1=x_1^2+x_2,\qquad \dot x_2=x_3,\qquad \dot x_3=u.$$

Set

$$z=\Phi(x)=\begin{bmatrix}x_1\\x_2+x_1^2\\x_3+2x_1(x_2+x_1^2)\end{bmatrix},\qquad
D\Phi(x)=\begin{bmatrix}1&0&0\\2x_1&1&0\\2x_2+6x_1^2&2x_1&1\end{bmatrix}.$$

With

$$u=-2z_2^2-2z_1z_3-2z_1-4z_2-3z_3,$$

the design closed loop is $\dot z=(z_2,z_3,-2z_1-4z_2-3z_3)=Az$, where

$$A=\begin{bmatrix}0&1&0\\0&0&1\\-2&-4&-3\end{bmatrix}.$$

## Two-axis homotopy

For $s\in[0,1]$, $\beta=0.4$, and $\lambda(s)=16\beta s^2(1-s)^2$, the approved chart is

$$H_s(x)=(1-s)x+s\Phi(x)+\lambda(s)x_2^2e_3
=\begin{bmatrix}x_1\\x_2+s x_1^2\\x_3+2s x_1(x_2+x_1^2)+\lambda(s)x_2^2\end{bmatrix}.$$

Thus $H_0=\mathrm{id}$ and $H_1=\Phi$ exactly, while $\lambda$ and $\lambda'$ vanish at both endpoints. Its triangular inverse is

$$a=q_1,\quad b=q_2-sa^2,\quad p=q_2+(1-s)a^2,\quad
x=H_s^{-1}(q)=\begin{bmatrix}a\\b\\q_3-2sap-\lambda(s)b^2\end{bmatrix}.$$

The Jacobian and determinant are

$$DH_s(x)=\begin{bmatrix}1&0&0\\2sx_1&1&0\\2sx_2+6sx_1^2&2sx_1+2\lambda(s)x_2&1\end{bmatrix},\qquad \det DH_s=1.$$

The explicit global inverse proves each $H_s$ is a global diffeomorphism. The transported physical axes are

$$x_1\text{-axis}: (a,sa^2,2sa^3),\qquad
x_2\text{-axis}: (0,b,\lambda(s)b^2),\qquad
x_3\text{-axis}: (0,0,c).$$

Both $x_1$ and $x_2$ axes bend for $0<s<1$. The $x_2$ axis is straight at $s=1$ because $H_1=\Phi$ maps it to a line. In the opening design-chart phase, the three $z$ axes are drawn **dashed** (13 dashes, dash/void ratio 0.62) with a **hollow** arrowhead, while the physical axes are drawn **solid black** with a **solid filled** arrowhead; the distinction is carried by the stroke style alone, with no geometric offset, because at $s=1$ the $z_2$ and $z_3$ axes are exactly coincident with the $x_2$ and $x_3$ axes. The design axes are drawn above the physical axes so the coloured dashes stay visible where the two frames overlap. The six labels are pushed to opposite sides of their common axis direction ($0.72$ inside the tip, $0.66$ further along, $0.20$ across) and are drawn fixed-orientation: they are **never rotated**, so each keeps one fixed, screen-upright orientation for the whole timeline and only its position follows the axis tip. Neither the axis stroke, nor the arrowhead, nor the other label overprints them, and no label is ever drawn on the equation card. The black physical axes are drawn from the longer span `PHYSICAL_AXIS_SPANS = ((-8.00,8.00),(-42.00,42.00),(-4.00,4.00))`, the coloured dashed axes keeping the design span `AXIS_SPANS = ((-6.00,6.00),(-32.00,32.00),(-3.20,3.20))`; the two frames stay collinear at $s=1$ and differ only in stroke style and extent. During the transition the dashed $z$ axes disappear and only the black physical axes deform through $H_s$ to $s=0$.

### Axis visibility, direction and continuity

An axis is the $H_s$ image of a straight source segment, so its *visible* part is the set of source parameters whose image lies inside the clip box. That set is bounded by **roots** of the box constraints, and the roots are computed by bisection on a fine bracket, so the visible end is a continuous function of $s$. Concretely, for the $x_2$ axis the transported curve is $(0,b,\lambda(s)b^2)$, and the constraint that bounds it is $\lvert\lambda(s)b^2\rvert\leq 3.30$, whose root is $b=\pm\sqrt{3.30/\lambda(s)}$ -- a smooth function of $s$ that diverges as $\lambda\to0$.

Sampling the clipped points and keeping the last surviving sample instead makes the visible end jump a whole sample whenever the boundary crosses one. On the $x_2$ axis the source sampling step is $0.7$ chart units, about $94$ raster pixels, and the measured discontinuity was **$161.9$ px in a single frame** near $s\approx0.71$ (and again near $s\approx0.29$, where the surviving-sample count changed from eleven to nine). The root-based interval removes this: the largest second difference of the tip trajectory over the whole morph is now $37.7$ px, against $155.0$ px for the sampled clip.

The **direction** of an axis at its positive end is the transported direction $DH_s e_i$, and the drawn arrowhead points along the projection of exactly that vector. For the $x_2$ axis, $DH_s e_2=(0,1,2\lambda(s)b)$, so the head points along the transported $x_2$ direction at every chart parameter -- verified to agree with the analytic $DH_s e_2$ projection to within $10^{-9}$. The head is a **screen-facing triangle**: the apex is the visible positive end, the base is a fixed distance behind it along the projected tangent, and the whole triangle is lifted back into the scene at the tip's own depth. A three-dimensional cone, by contrast, put its base ring in the plane perpendicular to the transported tangent; on the receding $x_2$ axis that ring projected almost onto the apex, so the arrow degenerated to a blob, and the helper vector used to orient the ring switched branch whenever the tangent came within $0.9$ of $e_z$ -- which, since $\lvert 2\lambda b\rvert/\sqrt{1+4\lambda^2b^2}>0.9$ for much of the morph, made the head flip orientation in mid-morph.

Finally, the axis, its arrowhead and its label all read the **same** geometry helper. The axis was previously clipped to the axis box while the label anchor was clipped to the narrower subject box, so at $s=0$ the $x_2$ head and the $x_2$ label were $217$ raster pixels apart; sharing one helper removes that class of disagreement by construction.

## Framing and the background net

The background coordinate net is a **single plane**, not a stack of three-dimensional layers: it lies in the physical $x_1$-$x_3$ plane $x_2=0$ and holds two families of equally spaced straight lines, constant $x_3$ running along $x_1$ and constant $x_1$ running along $x_3$, with one and the same world coordinate step $1.0$ in both families. One plane rather than many depth layers is what keeps the endpoint frame free of overlapping ghost lattices. The net is clipped in screen space rather than in chart space, so it runs past the raster border and bleeds to all four frame edges at the $x$-space endpoint $s=0$. The clip is a genuine segment clip whose fraction is mapped onto the 3D chord perspective-correctly, with $w=1/(f-z)$: the forward relation is $t=s w_A/((1-s)w_B+s w_A)$ and the code inverts it as $s=t w_B/((1-t)w_A+t w_B)$, so a boundary point reprojects exactly onto the border. Sampled anchors remain exact $H_s$ images of source samples; a clipped boundary lies on the rendered chordal approximation and deviates from the exact mapped curve by at most $0.33$ px (measured against the nearest segment of that curve). Equal world spacing projects to equal screen spacing because the display scale is uniform, $(1.15,1.15,1.15)$, and the camera is effectively orthographic: with focal distance $10^6$ the projection factor $f/(f-z)$ differs from one by less than $2\times10^{-7}$ across the whole scene. Measured on the projected endpoint geometry, the six horizontal gaps are all $139.38$ px and the twelve vertical gaps all $138.96$ px -- zero spread in each direction -- so the endpoint cells are square to $0.31\%$.

The square grid is the **$x$-space endpoint**; the opening $z$ chart and every intermediate frame show the same lattice warped. The lattice sources are fixed and are never replaced: the drawn net is always the $H_s$ image of those identical straight lines, so $H_s^{-1}$ maps each drawn stroke back onto its own source line in the $x_2=0$ plane, and the bent opening grid and the square endpoint grid correspond one-to-one. At an interior $s$ the transport moves the second coordinate through $q_2=x_2+s x_1^2$ -- the $s x_1^2$ term vanishes at $s=0$ and reaches its full $x_1^2$ at $s=1$ -- which bends the lines, changes their spacing, and squeezes the mapped lattice into a narrower screen band; there the lattice is still fully drawn and still the exact $H_s$ image of its sources, it just does not span the whole raster. The subject -- the three axes, the four highlighted trajectories and the state markers -- is clipped to its own wider box ($q_1\in[-6.10,6.10]$, $q_2\in[-13.40,13.40]$, $q_3\in[-3.30,3.30]$), which keeps every subject pixel inside the raster at every $s\in[0,1]$ and every model time while leaving room for the lengthened physical axes. The net stroke remains subordinate to the axes and the trajectories: width 1.4 at opacity .38 against axis width 2.6 and path width 3.0.

The three physical $x$ labels keep fixed upright glyphs throughout: each is drawn as a fixed-orientation $\mathrm{MathTex}$ at full size and only translated. Near $s=1$ the transported axes converge, so a placement derived purely from the local axis direction would let the glyphs collide with each other and with the coloured $z$ annotation. Each label is therefore nudged along a fixed screen direction that depends only on its axis index, by a constant screen distance; the push is a pure screen-space translation, so no label is ever rotated or rescaled, and it is a function of $s$ alone, so the layout is deterministic. Regression tests compare the *drawn* label rectangles -- not just their centres -- against each other, against each label's own tip geometry, and against the $z$ labels and hollow $z$ arrowheads at $s=0,0.25,0.5,0.75,1$.

The fixed top-left system card is drawn on opaque white paper, because the composition is filled edge to edge and empty background can no longer guarantee legibility. The card is `PANEL_PADDING_PX` (14 px) of paper larger on every side than its printed equations $(40,30)$–$(720,191)$, giving the card $(26,16)$–$(734,205)$. The net is masked out of exactly that rectangle — the reserved rectangle and the card are the same box, not a wider safety margin — so a net run is rejected outright when any of its drawn segments would enter it and no net line can touch the paper. The independent bottom-left conversion card is treated the same way, against its own measured rectangle $(26,787)$–$(364,1064)$.
The camera is a near-front view that is orthographic to within $2\times10^{-7}$: $\phi=88°$, $\theta=-88°$, zoom 0.90, focal distance $10^6$, and frame centre at the chart origin, so the equilibrium is drawn at the exact centre of the 1920×1080 raster. The third physical axis points straight up the screen, the first is the near-horizontal front axis, and the second recedes into the screen at about $45°$.

The camera pair is fixed by the *opening* coverage, and the reason is a hard geometric limit rather than a preference. Under this orthographic view the rotation row that produces screen $x$ is $(R_{00}, R_{01}, R_{02}) = (\sin|\theta|, \cos|\theta|, 0)$: the third entry is **identically zero** over the whole admissible range of $\phi$ and $\theta$, so a lattice point's screen $x$ is $R_{00}a + R_{01}a^2$ — it depends on the chart pair only through $a$. The constant-$x_3$ offset $c$ therefore cannot move a line horizontally at all; it only sets its row. That parabola has a vertex at $a^* = -R_{00}/(2R_{01})$, and its image is the leftmost column the plane can ever reach, whatever offsets are drawn. At $\phi=86°, \theta=-84°$ the vertex sat at pixel $x=629$, so a third of the frame was unreachable and widening the offset range only stacked strokes into a dark band at the fold. Near-square endpoint cells require $\phi = \theta + 180°$, and moving that pair to $88°/-88°$ puts the vertex at $x=-40$ — outside the raster — while keeping the projected $x_1$ and $x_3$ pitches equal ($139.64$ px each, ratio $1.0000$) and leaving $x_2$ separable at about $45°$ from the horizontal.

The cost of that choice is that $x_2$ now points nearly along the view direction, so one chart unit of $x_2$ projects to only $6.89$ px. Both the physical $x_2$ axis and the design $z_2$ axis therefore take long source spans ($\pm42$ and $\pm32$ chart units) and are capped by the axis clip box rather than by the span: the physical axis reads $579$ px long on the raster, the design axis $358$ px. Their shaft, arrowhead and label all stay inside the frame.

Both displayed systems are typeset left-aligned as a block, as a single left column inside a brace, so the rows line up on their left edge rather than on a common equals sign. The physical $\dot x_3$ equation continues on a second line of the *same* row (an `aligned` block), so it reads as one equation and never as a fourth equation. The coordinate conversion relation stays a separate line below the $z$ system.

## Displayed closed-loop systems

The design-chart equations are

$$\dot z_1=z_2,\qquad \dot z_2=z_3,\qquad
\dot z_3=-2z_1-4z_2-3z_3.$$

The conversion displayed with them is

$$z=\Phi(x)=(x_1,x_2+x_1^2,x_3+2x_1(x_2+x_1^2)),\qquad
x=\Phi^{-1}(z)=(z_1,z_2-z_1^2,z_3-2z_1z_2).$$

At the endpoint $s=0$, $q=x$ and the exact coupled physical system is

$$\begin{cases}
\dot x_1=x_1^2+x_2,\\
\dot x_2=x_3,\\
\dot x_3=-2x_1-(2x_1+3)x_3-2(x_2+x_1^2)(x_2+3x_1^2+3x_1+2).
\end{cases}$$

The equations live on two independent fixed cards. The top-left card shows the design system at the opening, then switches to the physical system at the endpoint, with no intermediate equation panel. The bottom-left card shows both directions of the coordinate conversion for the whole timeline, including the chart morph, because it states the coordinate relation itself and is not part of either system. No vector-field or streamline layer is rendered; the coordinate net, physical axes, complete static trajectories, and moving state markers use the approved shared $H_s$ map.

## Solution and stability

The exact design-coordinate solution for $z(0)=(p,q,r)^T$, $a=2p+2q+r$, $b=-p-2q-r$, $c=p+q$ is

$$\begin{aligned}z_1(t)&=e^{-t}(a+b\cos t+c\sin t),\\z_2(t)&=e^{-t}(-a+(c-b)\cos t-(b+c)\sin t),\\z_3(t)&=e^{-t}(a-2c\cos t+2b\sin t).\end{aligned}$$

The physical solution is $x(t)=\Phi^{-1}(z(t))$. With

$$S=\begin{bmatrix}2&2&1\\-1&-2&-1\\1&1&0\end{bmatrix},\qquad
M=\begin{bmatrix}-1&0&0\\0&-1&1\\0&-1&-1\end{bmatrix},$$

$SA=MS$, hence $W(x)=\frac12\lVert S\Phi(x)\rVert^2$ is proper, positive definite, and $\dot W=-2W$: the equilibrium is globally asymptotically stable. This does not establish global exponential stability in physical Euclidean norm. For $x(0)=(R,0,0)$, $x_1(\pi)=e^{-\pi}(3R+4R^2+4R^3)$, so $\lVert x(\pi)\rVert/\lVert x(0)\rVert$ is unbounded as $R\to\infty$.

## Presentation and verification contract

The 16:9, 1920×1080, 30 fps scene shows the **dashed** coloured $z$ axes and the **solid black** $x$ axes at $s=1$, fades away the former while the latter and the single-plane physical coordinate net deform through $H_s$, and ends at the $x$-chart endpoint. The static magenta solution curves remain complete throughout and stay inside the raster, with only their solid state markers moving. No vector-field or streamline layer is included. The background net is clipped in screen space; it covers the raster edge to edge horizontally at the $x$-space endpoint $s=0$ and at the opening parameter, and at intermediate chart parameters the same fixed lines are transported by $H_s$ into a narrower band. The subject is clipped to its own wider chart box so the trajectories never leave the frame. The offset set is a hybrid: the endpoint-visible band $|c|\le 6$ keeps a uniform $c$ step (squareness), while the far offsets are uniform in the opening crossing $a_0$ (screen-column evenness). Both are the same fixed straight lines $x_3=c$ in the same plane.
