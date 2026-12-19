MARKET RISK FROM SCRATCH

Market Risk course project, ESILV, 4th year, Financial Engineering major (2026-2027).

Five market risk problems solved end to end, from estimation on real data to the interpretation of the results: non-parametric VaR, Monte Carlo VaR of an option, extreme value theory, optimal portfolio liquidation and multiscale analysis of exchange rates.

All the code is written in pure Python, using only the math module from the standard library, with no package at all (no numpy, pandas or scipy). The estimators, the Gaussian distribution, the random number generator and the wavelets are all coded by hand. Question D is also available in VBA.

The full report (method, choices, results and interpretation) is in report/rapport.pdf. The report is written in French.


THE FIVE QUESTIONS

Question A: non-parametric historical VaR with a Laplace kernel, followed by an out-of-sample validation (Natixis, 2015-2018).
Result: the 99% VaR is 5.93%, but it is exceeded only 0.2% of the time in 2017-2018. The model overestimates the risk of a calmer period.

Question B: Monte Carlo VaR of a call option, with a geometric Brownian motion, exponential weighting and the Black-Scholes formula (Natixis, 2015-2018).
Result: once in 100 days, the call loses more than half of its value in a single day (leverage effect).

Question C: extreme value theory, with the Pickands estimator on both tails and the extremal index estimated with the runs method (Natixis, 2015-2018).
Result: the loss tail is heavy (xi around 0.17) and extreme events come in clusters (theta around 0.72).

Question D: Almgren-Chriss model, with the estimation of all parameters and an hourly liquidation strategy (intraday trades from tutorial 4).
Result: the stock is sold slightly faster at the start than at a constant pace, but the linear impact is not realistic for very large positions.

Question E: multiresolution correlation with Haar wavelets, Epps effect, Hurst exponent and annualized volatility (GBPEUR, SEKEUR and CADEUR at a 15-minute frequency, tutorial 5).
Result: an Epps effect appears for two of the three pairs, and the square-root-of-time rule is strongly wrong for the pound (H around 0.59).


REPOSITORY CONTENT

report/
    rapport.pdf: full report (23 pages, in French)
    rapport.tex: LaTeX source of the report
code/
    question_a.py: VaR with a Laplace kernel
    question_b.py: Monte Carlo VaR of the call
    question_c.py: extreme values (Pickands, extremal index)
    question_d.py: Almgren-Chriss in Python
    question_d_vba.bas: Almgren-Chriss in VBA
    question_e.py: Haar wavelets and Hurst exponent
data/
    natixis.csv: Natixis closing prices, 2015-2018
    dataset_td4.csv: intraday trades (tutorial 4)
    dataset_td5.csv: exchange rates at a 15-minute frequency (tutorial 5)

The data files are the ones provided in the course. The original Excel files of tutorials 4 and 5 were saved as CSV (semicolon separator), without changing any value.


RUNNING THE CODE

Python 3 is enough, nothing needs to be installed. From the root of the repository, run:
python3 code/question_a.py
python3 code/question_b.py
python3 code/question_c.py
python3 code/question_d.py
python3 code/question_e.py

Each program reads its data in the data folder and prints its results in the terminal. The parameters that can be changed (confidence level alpha, number of simulations, etc.) are set at the start of the main program of each file.

VBA version of question D: open the Excel file of tutorial 4 (sheet Ex 2), press Alt + F11, then Insert > Module, paste the content of code/question_d_vba.bas and run the QuestionD macro. The results are written in a new sheet and are the same as those of question_d.py.


COMPILING THE REPORT

From the report folder, run twice: pdflatex rapport.tex
The report includes the code files automatically from the code folder.


METHOD CHOICES

The subject leaves several parameters open. Each choice is explained in the report and in the code (NDA comments). The main ones:
Question A: kernel bandwidth from Silverman's rule, adjusted to the variance of the Laplace kernel.
Question B: geometric Brownian motion, exponential weighting with a half-life of one month (lambda = 0.03), 100,000 simulations, and an analysis with and without drift.
Question C: average of the Pickands estimator for k between 20 and 80, because of its instability, and runs of 5 days above a threshold of about 3% of the days.
Question D: one trade per hour, and a permanent impact measured 150 trades after each trade.
Question E: log returns, Haar coefficients computed at every date with overlapping windows, and one day = 96 quotes of 15 minutes.
