import math


#read the td5 dataset saved in csv with ;
#input : path of the csv file
#output : list of dates and list of the 3 series of average prices (gbpeur, sekeur, cadeur)
#the average price is (high+low)/2 like asked in the subject
def read_fx(path) :
    dates=[]
    series=[[],[],[]]
    file=open(path, "r")
    lines=file.read().splitlines() #toutes les lignes du fichier
    file.close()
    #go through the lines without the header
    for line in lines[1:] :
        #skip the empty lines
        if line.strip()=="" :
            continue
        parts=line.split(";") #date then high and low of each rate
        dates.append(parts[0])
        #moyenne du high et du low pour chaque taux
        for c in range(3) :
            series[c].append((float(parts[1+2*c])+float(parts[2+2*c]))/2)
    return dates, series


#log returns of a price series for a given step
#input : list of prices, step in number of quotes
#output : list of ln(p_i/p_(i-step)) for all possible i
#with step=1 we get the returns on the smallest time step (15 min)
#NDA : on prend des log rendements car ils s'additionnent, donc la somme de 2^j rendements est le rendement sur 2^j pas
def compute_log_returns(prices, step) :
    returns=[]
    #one return for each i, the windows can overlap
    for i in range(step, len(prices)) :
        returns.append(math.log(prices[i]/prices[i-step]))
    return returns


#haar scaling coefficients of the returns at scale 2^j
#input : list of returns, scale j
#output : list of coefficients, one for each date, with overlap
#with the haar scaling fct phi=1[0,1) the coefficient is the sum of 2^j returns divided by 2^(j/2)
def haar_coefficients(returns, j) :
    width=2**j
    coefficients=[]
    total=sum(returns[:width]) #somme de la premiere fenetre
    coefficients.append(total/math.sqrt(width))
    #slide the window of one step each time
    for k in range(width, len(returns)) :
        total+=returns[k]-returns[k-width]
        coefficients.append(total/math.sqrt(width))
    return coefficients


#correlation of two lists
#input : two lists of same length
#output : correlation coefficient
def correlation(a, b) :
    n=len(a)
    mean_a=sum(a)/n
    mean_b=sum(b)/n
    cov=0
    var_a=0
    var_b=0
    #sommes pour la covariance et les deux variances
    for i in range(n) :
        cov+=(a[i]-mean_a)*(b[i]-mean_b)
        var_a+=(a[i]-mean_a)**2
        var_b+=(b[i]-mean_b)**2
    return cov/math.sqrt(var_a*var_b)


#mean of the squared increments of the log price
#input : list of prices, step in number of quotes
#output : m2, estimate of e(|x(t+step)-x(t)|^2)
def mean_square_increment(prices, step) :
    returns=compute_log_returns(prices, step)
    total=0
    #sum of the squared increments
    for r in returns :
        total+=r**2
    return total/len(returns)


#hurst exponent with the estimator of the course
#input : list of prices, step of one day in number of quotes
#output : h=log2(m2'/m2)/2 with m2 for one day and m2' for two days
#for a fbm the ratio is 2^(2h)
#NDA : on garde tous les accroissements (avec recouvrement), sinon h change trop selon le jour de depart
def hurst_exponent(prices, day) :
    m2=mean_square_increment(prices, day)
    m2_bis=mean_square_increment(prices, 2*day)
    return 0.5*math.log(m2_bis/m2)/math.log(2)


#standard deviation of a list
#input : list of values
#output : standard deviation (with n-1)
def compute_std(values) :
    n=len(values)
    mean=sum(values)/n
    total=0
    #sum of the squared gaps to the mean
    for v in values :
        total+=(v-mean)**2
    return math.sqrt(total/(n-1))


#main prg
names=["gbpeur","sekeur","cadeur"]
dates, series=read_fx("data/dataset_td5.csv")
returns=[]
#rendements sur le plus petit pas de temps pour chaque taux
for c in range(3) :
    returns.append(compute_log_returns(series[c], 1))
print("question a : multiresolution correlation")
#chaque echelle j, de 15 min a 2^10 fois 15 min
for j in range(11) :
    coefficients=[]
    #haar coefficients of the 3 rates at this scale
    for c in range(3) :
        coefficients.append(haar_coefficients(returns[c], j))
    hours=2**j*15/60 #scale in hours
    print("j =", j, "(", hours, "h ) :", names[0], names[1], correlation(coefficients[0], coefficients[1]), ",", names[0], names[2], correlation(coefficients[0], coefficients[2]), ",", names[1], names[2], correlation(coefficients[1], coefficients[2]))
print("question b : hurst exponent and annualized volatility")
day=96 #NDA : le marche des changes cote 24h sur 24, donc un jour de bourse = 96 cotations de 15 min
year=252 #NDA : 252 jours de bourse par an
#same work for each rate
for c in range(3) :
    h=hurst_exponent(series[c], day)
    daily_vol=compute_std(compute_log_returns(series[c], day)) #volatility of the daily returns
    print(names[c], ": h =", h, ", daily vol =", daily_vol, ", annualized vol with h =", daily_vol*year**h, ", with sqrt(252) =", daily_vol*math.sqrt(year))
