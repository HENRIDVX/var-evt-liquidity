import math


#read the td4 dataset saved in csv with ;
#input : path of the csv file
#output : lists of times, spreads, volumes, signs and prices
#the volume is set to none when it is not known
def read_dataset(path) :
    times=[]
    spreads=[]
    volumes=[]
    signs=[]
    prices=[]
    file=open(path, "r")
    lines=file.read().splitlines() #all the lines of the file
    file.close()
    #on parcourt les lignes sans l'en tete
    for line in lines[1:] :
        #skip the empty lines
        if line.strip()=="" :
            continue
        parts=line.split(";") #time, spread, volume, sign, price
        times.append(float(parts[0]))
        spreads.append(float(parts[1]))
        #the volume can be empty
        if parts[2]=="" :
            volumes.append(None)
        else :
            volumes.append(float(parts[2]))
        signs.append(float(parts[3]))
        prices.append(float(parts[4]))
    return times, spreads, volumes, signs, prices


#linear regression y=a*x+b with the least squares
#input : list x and list y of same length
#output : slope a, intercept b and r2
def linear_regression(x, y) :
    n=len(x)
    mean_x=sum(x)/n
    mean_y=sum(y)/n
    cov=0
    var_x=0
    #sommes pour la covariance et la variance de x
    for i in range(n) :
        cov+=(x[i]-mean_x)*(y[i]-mean_y)
        var_x+=(x[i]-mean_x)**2
    a=cov/var_x
    b=mean_y-a*mean_x
    sum_res=0
    sum_tot=0
    #residuals to get the r2
    for i in range(n) :
        sum_res+=(y[i]-a*x[i]-b)**2
        sum_tot+=(y[i]-mean_y)**2
    return a, b, 1-sum_res/sum_tot


#price impact of the trades with a known volume
#input : volumes, signs, prices, lag in number of trades, power of the volume
#output : slope (impact per share if power=1) and r2 of the regression
#we regress p_(i+lag)-p_i on sign*volume^power, only where the volume is known
def estimate_impact(volumes, signs, prices, lag, power) :
    x=[]
    y=[]
    #look at the trades that have a price lag trades later
    for i in range(len(prices)-lag) :
        #seulement si le volume est connu
        if volumes[i]!=None :
            x.append(signs[i]*volumes[i]**power)
            y.append(prices[i+lag]-prices[i])
    a, b, r2=linear_regression(x, y)
    return a, r2


#volatility of the price for one hour
#input : times in day unit and prices
#output : standard deviation of the hourly price changes
def hourly_volatility(times, prices) :
    hourly_prices=[prices[0]]
    #price just before each hour 1/24, 2/24, ..., 24/24
    for h in range(1, 25) :
        last=prices[0]
        #on regarde tous les trades
        for i in range(len(times)) :
            #last price before the time h/24
            if times[i]<h/24 :
                last=prices[i]
        hourly_prices.append(last)
    changes=[]
    #price change during each hour
    for h in range(1, 25) :
        changes.append(hourly_prices[h]-hourly_prices[h-1])
    mean=sum(changes)/len(changes)
    total=0
    #variance of the hourly changes
    for c in changes :
        total+=(c-mean)**2
    return math.sqrt(total/(len(changes)-1))


#optimal liquidation of almgren and chriss
#input : quantity x_total, number of steps n_steps, kappa
#output : list of holdings x_k after each step and list of sold quantities n_k
#x_k=x_total*sinh(kappa*(n_steps-k))/sinh(kappa*n_steps)
def almgren_chriss_strategy(x_total, n_steps, kappa) :
    holdings=[]
    sales=[]
    #holding after each hour k
    for k in range(n_steps+1) :
        holdings.append(x_total*math.sinh(kappa*(n_steps-k))/math.sinh(kappa*n_steps))
    #quantity sold during each hour
    for k in range(1, n_steps+1) :
        sales.append(holdings[k-1]-holdings[k])
    return holdings, sales


#expected loss and standard deviation of the loss of a strategy
#input : x_total, holdings, sales, half spread xi, gamma, eta_hat, hourly volatility sigma
#output : expected loss and standard deviation of the loss
#e=xi*x+gamma*x^2/2+eta_hat*sum(n_k^2) and var=sigma^2*sum(x_k^2)
def loss_moments(x_total, holdings, sales, xi, gamma, eta_hat, sigma) :
    sum_n2=0
    #sum of the squared sales
    for n in sales :
        sum_n2+=n**2
    sum_x2=0
    #sum of the squared holdings after each hour
    for x in holdings[1:] :
        sum_x2+=x**2
    expected=xi*x_total+gamma*x_total**2/2+eta_hat*sum_n2
    return expected, sigma*math.sqrt(sum_x2)


#main prg
times, spreads, volumes, signs, prices=read_dataset("data/dataset_td4.csv")
xi=sum(spreads)/len(spreads)/2 #half spread
sigma=hourly_volatility(times, prices) #volatility for one hour
impact, r2_lin=estimate_impact(volumes, signs, prices, 1, 1) #impact juste apres le trade
gamma, r2_perm=estimate_impact(volumes, signs, prices, 150, 1) #NDA : impact permanent = ce qui reste 150 trades apres (environ 3h et demie), l'impact a fini de baisser
eta=impact-gamma #temporary part, so eta/tau per share with tau=1 hour
eta_hat=eta-gamma/2
sqrt_impact, r2_sqrt=estimate_impact(volumes, signs, prices, 1, 0.5) #same regression with the square root of the volume
print("half spread xi :", xi)
print("hourly volatility sigma :", sigma)
print("immediate impact per share :", impact, ", r2 :", r2_lin)
print("permanent impact gamma :", gamma)
print("temporary impact eta :", eta, ", eta_hat :", eta_hat)
print("r2 with the volume :", r2_lin, ", r2 with the square root of the volume :", r2_sqrt)
lam=1e-6 #NDA : aversion au risque de 1e-6 par euro, comme au td4 (aversion relative de 1 pour environ 1 million d'euros)
n_steps=24 #one transaction each hour
kappa=math.acosh(1+lam*sigma**2/(2*eta_hat))
print("kappa :", kappa)
#NDA : trois tailles comme au td4, petite (100), moyenne (10 000, environ 10% du volume du jour) et enorme (200 000)
for x_total in [100,10000,200000] :
    holdings, sales=almgren_chriss_strategy(x_total, n_steps, kappa)
    expected, std=loss_moments(x_total, holdings, sales, xi, gamma, eta_hat, sigma)
    print("x =", x_total, ": expected loss =", expected, ", std of the loss =", std, ", loss / value =", expected/(x_total*prices[-1]))
print("share of x sold each hour :", [round(n/x_total, 4) for n in sales])
