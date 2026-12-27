# Spectral data attribution

## CIE 1931 observer and D65

The `X`, `Y`, and `Z` columns in `data.csv` are adapted from the following
International Commission on Illumination (CIE) datasets. The source datasets
and adapted XYZ weights are licensed under [Creative Commons Attribution-ShareAlike
4.0 International](https://creativecommons.org/licenses/by-sa/4.0/).

- International Commission on Illumination (CIE), Vienna, Austria (2019),
  *Colour-matching functions of CIE 1931 standard colorimetric observer*.
  [DOI](https://doi.org/10.25039/CIE.DS.xvudnb9b) · [Data](https://files.cie.co.at/Publications-datasets/CIE_xyz_1931_2deg.csv) · [License metadata](https://files.cie.co.at/Publications-datasets/CIE_xyz_1931_2deg.csv_metadata.json)
- International Commission on Illumination (CIE), Vienna, Austria (2019),
  *CIE standard illuminant D65*.
  [DOI](https://doi.org/10.25039/CIE.DS.hjfjmt59) · [Data](https://files.cie.co.at/Publications-datasets/CIE_std_illum_D65.csv) · [License metadata](https://files.cie.co.at/Publications-datasets/CIE_std_illum_D65.csv_metadata_v2.json)

Changes applied to the source data: restrict both datasets to the inclusive
380–780 nm interval at 1 nm sampling, multiply each of the three matching
functions by D65 at the same wavelength, then divide all three columns by the
sum of the resulting Y column over that interval.

## Measured metal optical constants

The metal columns use measured records from the RefractiveIndex.INFO database,
published under the [CC0 1.0 Universal Public Domain Dedication](https://creativecommons.org/publicdomain/zero/1.0/).
M. N. Polyanskiy, *Refractiveindex.info database of optical constants*,
Scientific Data **11**, 94 (2024). [DOI](https://doi.org/10.1038/s41597-023-02898-2) · [Database license](https://refractiveindex.info/about)

- **Au, Ag, Cu** — P. B. Johnson and R. W. Christy, *Optical constants of the noble metals*,
  Phys. Rev. B **6**, 4370–4379 (1972). [DOI](https://doi.org/10.1103/PhysRevB.6.4370) · [Au record][au] · [Ag record][ag] · [Cu record][cu]
- **Fe** — P. B. Johnson and R. W. Christy, *Optical constants of transition metals: Ti, V, Cr, Mn, Fe, Co, Ni, and Pd*,
  Phys. Rev. B **9**, 5056–5070 (1974). [DOI](https://doi.org/10.1103/PhysRevB.9.5056) · [Fe record][fe]
- **Al** — K. M. McPeak, S. V. Jayanti, S. J. P. Kress, S. Meyer, S. Iotti, A. Rossinelli, and D. J. Norris,
  *Plasmonic films can easily be better: Rules and recipes*, ACS Photonics **2**, 326–333 (2015).
  The sample was thermally evaporated, template-stripped aluminum. [DOI](https://doi.org/10.1021/ph5004237) · [Al record][al]

Changes applied to the source data: convert wavelengths from micrometres to
nanometres and linearly interpolate each of the dimensionless real index `n`
and extinction coefficient `k` to the 1 nm grid. The source samples bracket
both endpoints.

[au]: https://github.com/polyanskiy/refractiveindex.info-database/blob/e6d15e364f70de1cad8a96a20f75689f2fba8b21/database/data/main/Au/nk/Johnson.yml
[ag]: https://github.com/polyanskiy/refractiveindex.info-database/blob/e6d15e364f70de1cad8a96a20f75689f2fba8b21/database/data/main/Ag/nk/Johnson.yml
[cu]: https://github.com/polyanskiy/refractiveindex.info-database/blob/e6d15e364f70de1cad8a96a20f75689f2fba8b21/database/data/main/Cu/nk/Johnson.yml
[fe]: https://github.com/polyanskiy/refractiveindex.info-database/blob/e6d15e364f70de1cad8a96a20f75689f2fba8b21/database/data/main/Fe/nk/Johnson.yml
[al]: https://github.com/polyanskiy/refractiveindex.info-database/blob/e6d15e364f70de1cad8a96a20f75689f2fba8b21/database/data/main/Al/nk/McPeak.yml
