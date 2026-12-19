import math


#read the natixis file and give the dates and the prices
#input : path of the csv file
#output : list of dates [day,month,year] and list of prices
def read_prices(path) :
    dates=[]
    prices=[]
    file=open(path, "r")
    lines=file.read().splitlines() #all the lines of the file
    file.close()
    #go through the lines without the header
    for line in lines[1:] :
        #on saute les lignes vides
        if line.strip()=="" :
            continue
        parts=line.split(";") #date et prix
        day, month, year=parts[0].split("/")
        dates.append([int(day),int(month),int(year)])
        prices.append(float(parts[1]))
    return dates, prices


#daily log returns of the prices
#input : list of prices
#output : list of log returns ln(p_t/p_t-1)
#NDA : on prend un mouvement brownien geometrique (brownien sur le log du prix) comme dans black scholes, donc on utilise les log rendements
def compute_log_returns(prices) :
    log_returns=[]
    #loop on all days except the first one
    for i in range(1, len(prices)) :
        log_returns.append(math.log(prices[i]/prices[i-1]))
    return log_returns


#estimate drift and volatility with an exponential weighting
#input : list of log returns, decay param lam
#output : daily drift m and daily volatility sigma of the log returns
#the weight of a return k days before the last date is exp(-lam*k)
#NDA : lam=0.03 comme dans le cours, demi vie d'environ 23 jours soit un mois comme la maturite du call, et environ 67 jours de donnees effectives
def estimate_brownian_params(log_returns, lam) :
    n=len(log_returns)
    weights=[]
    #weight of each day, the last day has the biggest one
    for i in range(n) :
        weights.append(math.exp(-lam*(n-1-i)))
    total_weight=sum(weights)
    m=0
    #weighted mean of the log returns
    for i in range(n) :
        m+=weights[i]*log_returns[i]/total_weight
    variance=0
    #weighted variance around the mean
    for i in range(n) :
        variance+=weights[i]*(log_returns[i]-m)**2/total_weight
    return m, math.sqrt(variance)


seed=1 #state of our random generator


#uniform random number with a linear congruential generator
#input : nothing, it uses the global state seed
#output : one number in ]0,1[
#NDA : generateur de park et miller, x_(n+1)=16807*x_n mod (2^31-1), x reste entre 1 et 2^31-2 donc u n'est jamais 0
def draw_uniform() :
    global seed
    seed=(16807*seed)%2147483647 #nombre suivant de la suite
    return seed/2147483647


#one gaussian number with the box muller method
#input : nothing
#output : one draw of a n(0,1) var
def draw_gaussian() :
    u1=draw_uniform() #in ]0,1[ so the log is ok
    u2=draw_uniform()
    return math.sqrt(-2*math.log(u1))*math.cos(2*math.pi*u2)


#cdf of the standard gaussian distrib
#input : real number x
#output : p(z<=x) for z of law n(0,1)
#NDA : on calcule 1/2 + integrale de 0 a |x| de la densite avec la methode de simpson (50 intervalles)
def gaussian_cdf(x) :
    n=50
    h=abs(x)/n
    total=math.exp(0)+math.exp(-x**2/2)
    #weights 1, 4, 2, 4, ..., 2, 4, 1 of simpson
    for i in range(1, n) :
        #odd points have weight 4 and even points weight 2
        if i%2==1 :
            total+=4*math.exp(-(i*h)**2/2)
        else :
            total+=2*math.exp(-(i*h)**2/2)
    integral=total*h/3/math.sqrt(2*math.pi)
    #the integral from 0 to x is symmetric
    if x>=0 :
        return 0.5+integral
    return 0.5-integral


#black scholes price of a call with zero rate and zero dividend
#input : spot s, strike k, daily volatility sigma, maturity t in trading days
#output : price of the call
#sigma and t are both in days so sigma*sqrt(t) is the volatility until maturity
def black_scholes_call(s, k, sigma, t) :
    vol=sigma*math.sqrt(t) #volatilite jusqu'a la maturite
    d1=(math.log(s/k)+vol**2/2)/vol
    d2=d1-vol
    return s*gaussian_cdf(d1)-k*gaussian_cdf(d2)


#monte carlo var of the call at a one day horizon
#input : last price s0, params m and sigma, number of simulations n_sim, level alpha
#output : price of the call today and var of its price variation
#the call is at the money with one month maturity, so the strike is s0
#NDA : un mois fait 21 jours de bourse, donc il reste 20 jours apres un jour
def compute_call_var(s0, m, sigma, n_sim, alpha) :
    maturity=21 #un mois en jours de bourse
    call_today=black_scholes_call(s0, s0, sigma, maturity)
    variations=[]
    #simulate the price in one day and the call price that goes with it
    for i in range(n_sim) :
        s1=s0*math.exp(m+sigma*draw_gaussian()) #prix de l'action dans un jour
        call_tomorrow=black_scholes_call(s1, s0, sigma, maturity-1)
        variations.append(call_tomorrow-call_today) #variation arithmetique du call
    variations.sort()
    index=int((1-alpha)*n_sim) #position du quantile empirique 1-alpha
    return call_today, -variations[index]


#prg principal
alpha=0.99 #confidence level of the var, change it here
lam=0.03 #decroissance de la ponderation exponentielle
n_sim=100000 #NDA : avec 1000 il y a seulement 10 tirages dans la queue a 1%, avec 100000 le quantile est bien plus precis
dates, prices=read_prices("data/natixis.csv")
log_returns=compute_log_returns(prices)
m, sigma=estimate_brownian_params(log_returns, lam)
s0=prices[-1] #price at the last date of 2018
print("daily drift m :", m)
print("daily volatility sigma :", sigma)
print("price of the stock on", dates[-1], ":", s0)
#NDA : on fait deux cas, avec la derive estimee et avec une derive a 0, pour voir son effet sur la var
for case_m in [m,0] :
    seed=1 #same random numbers for the two cases
    call_today, call_var=compute_call_var(s0, case_m, sigma, n_sim, alpha)
    print("drift used :", case_m)
    print("price of the call today :", call_today)
    print("var of the call at level", alpha, ":", call_var)
