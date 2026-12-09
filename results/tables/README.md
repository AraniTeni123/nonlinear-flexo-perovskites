# Tables of the paper as CSV

Written by tools/extract_tables.py from the manuscript source (body.tex); the numbers are the printed
ones. In each CSV an empty first cell is filled down from the row above, footnote marks are in the 'notes' column,
and cells still being computed are empty with 'pending' in 'notes'.

## table_bulk.csv (tab:bulk)

Reference properties of the PBEsol main cells (clamped cubic cells): lattice constant a (Å), polarization P_0 of the DFT polar minimum (C/m^2), clamped-ion C_44 at long wavelength at P=0 and P_0 (GPa), and the lowest transverse force-constant eigenvalue κ_⊥ of the polar state (eV/Å^2; negative: the polarization would rotate). PbTiO3-s is the cell held at the strain of P_0 (a=3.882 Å, c=4.042 Å; only N=8 frames).

- note a: 0.3% above the PBEsol minimum, 3.973 Å; kept as the lattice constant of the BaTiO3 walls.

## table_coef.csv (tab:coef)

Polarization dependence of the transverse coupling (N=8, fixed soft-mode pattern, unit weights): the fit Δf(x)=c_2x^2+c_4x^4 (V) over the seven backgrounds 0≤x≤1, with standard errors in brackets, f_2=c_2/P_0^2 (V m^4C^-2), and the change Δf(P_0) (V; mass weights in brackets). The coupling at P=0, convention-dependent, is f_0=-0.592, -1.387, -1.086 and -1.248 V (unit weights) for BaTiO3, KNbO3, PbTiO3 and CaTiO3. Higher-order coefficients depend on the fitted range (paper section 'sbulk').

- note a: BaTiO3 in LDA (repeat cell), a=3.935 Å, P_0=0.193 C/m^2 (PBEsol: 3.984 Å, 0.279 C/m^2); f_0=-0.555 V; standard error of c_4 0.0025.

## table_walls.csv (tab:walls)

Domain-wall readings (unit weights): offset between the domains Δu (Å), effective coupling f_44^eff=-C_44Δu/(2P_0) (V), and Δ_E=f_44^eff-f_dom/2 (V), against the prediction frozen from bulk data before the walls were computed and its registered band R1q (V). A constant coupling on the domain pattern gives Δ_E=0 and the offset Δu_0 (Å). The LDA cells are at the lattice constants of Ref. [DS22], whose AO walls give f_44^eff=-0.676 V (KNbO3) and -0.395 V (PbTiO3).

- note a: Mean of the AO- and BO2-centred walls, as R1 reads it; their f_44^eff differ by 0.003 V (KNbO3) and 0.015 V (PbTiO3) (R4).
- not yet in the table: PBEsol walls of CaTiO3

## table_ds.csv (tab:ds)

Overestimate of the converse flexoelectric wall coupling by the constant-coefficient model of Ref. [DS22], Δ (V; LDA; mean of AO- and BO2-centred walls; unit weights, mass weights in brackets), with their P_0 (C/m^2), against this work: Δ_nl (V) from the bulk slopes at their P_0 (N=8 to long wavelength) and Δ_E (V) of our AO walls (table_walls.csv).

- note a: Compressed cell.
- note b: LDA repeat cell; the PBEsol slopes give 0.072–0.077 V.

## table_temp.csv (tab:temp)

Quasi-static temperature mapping (paper section 'temp') with the Landau potentials of Refs. [LCC05,Liang09,Haun87]: Curie temperature T_c (°C), spontaneous polarization just below T_c (C/m^2), jump of the coupling at T_c (V; unit weights, mass weights in brackets), and the temperature T^* at which the coupling changes sign in unit weights (°C).

- note a: No sign change between 225 °C and T_c, in either convention.
- note b: Only when P_s is mapped in absolute terms.
