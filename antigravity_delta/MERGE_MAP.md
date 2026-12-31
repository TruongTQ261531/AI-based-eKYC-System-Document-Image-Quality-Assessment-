# Integration map

The reference paper and supplement are immutable inputs. The base Ekyc.tex SHA-256 is 90caa1aea8e93392acd2f157d04be2638e8d3cb831ed77f744db87dcc10df988. The composer refuses another base or an existing destination. It writes a new source tree in the supplied external directory. Inspect that tree before incorporating any edits.

| Destination | Input and treatment |
|---|---|
| Section 2 | Insert tables/work.tex before Research gap. Append docs/verified.bib once. Keys beginning with ag are distinct from the base. Resolve appendix citations from the final AUX file. |
| Section 3.1 | Replace the suites table with A, reusing its label. Follow it with C for composition and B for common validation. Class counts come from data/models.json. |
| Sections 3.3 and 4.2 | Pair the new coverage language with tables/transfer.tex in place of the averaged Table 3. Keep empty risk undefined. |
| Section 3.4 | Move whole-card quality, Tenengrad, fixed NA-TTA, both grids and boosted stumps to field-selection controls. Keep the pixel filter and the existing bisection checks. See docs/controls.md for the exact cut list. |
| Section 3.6 | Append the tool and verification statement. Preserve the two-reader audit scope. No change to the original calibration audit. |
| Section 4 | D replaces repeated synthetic queue results. Add the matched-reader paragraph after the stop analysis. Insert outcomes in the infrastructure subsection. |
| Sections 4.3 and 5 | When the ten complete blocks are available, use times and decisioncost together. Preserve the separate earlier measurements in S35. Use latency for the unrounded mobile ratio audit. Table D precedes the mobile latency table. |
| Supplement | Retain all S and H identifiers. Update the navigation map for Tables 4 and 5. Append the intervention, timing, clipping and mechanism results. The ordinal IDs refer to separate analyses, never extra samples. |
| Availability | The existing anonymous link is retained. This update does not establish what bytes are currently hosted there. Confirm archive contents separately before submission. |

From this directory use an absolute, new directory outside the checkout.

~~~sh
bash compose.sh "$DESTINATION"
python -B src/pdfcheck.py "$DESTINATION"
~~~

The composer applies source substitutions only to the matching immutable base. If the base changes, rebase the insertions by section and run the citation, layout and evidence checks again. Keep the original sources, frozen archive and control outputs unchanged.
