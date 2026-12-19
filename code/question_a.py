import math


#read the natixis file and give the dates and the prices
#input : path of the csv file
#output : list of dates [day,month,year] and list of prices
#the file uses ; between the date and the price
def read_prices(path) :
    dates=[]
    prices=[]
    file=open(path, "r")
    lines=file.read().splitlines() #all the lines of the file
    file.close()
    #go through the lines without the header
    for line in lines[1:] :
        #skip the empty lines
        if line.strip()=="" :
            continue
        parts=line.split(";") #date and price
        day, month, year=parts[0].split("/")
        dates.append([int(day),int(month),int(year)])
        prices.append(float(parts[1]))
    return dates, prices


#compute the daily price returns
#input : list of dates and list of prices
#output : list of the year of each return and list of returns
def compute_returns(dates, prices) :
    years=[]
    returns=[]
    #loop on all days except the first one
    for i in range(1, len(prices)) :
        returns.append(prices[i]/prices[i-1]-1) #rendement arithmetique du jour i
        years.append(dates[i][2]) #year of day i
    return years, returns


#keep only the returns between two years
#input : years, returns, first year and last year of the period
#output : list of the returns of the period
def select_period(years, returns, first_year, last_year) :
    selected=[]
    #look at each return
    for i in range(len(returns)) :
        #keep it if its year is in the period
        if first_year<=years[i]<=last_year :
            selected.append(returns[i])
    return selected


#standard deviation of a sample
#input : list of values
#output : standard deviation (with n-1)
#needed for the bandwidth of the kernel
def compute_std(values) :
    n=len(values)
    mean=sum(values)/n #mean of the sample
    total=0
    #somme des ecarts au carre a la moyenne
    for v in values :
        total+=(v-mean)**2
    return math.sqrt(total/(n-1))


#bandwidth h of the kernel
#input : list of returns
#output : value of h
#NDA : le sujet ne donne pas h, on prend la regle de silverman 1.06*sigma*n^(-1/5)
#elle est faite pour un noyau de variance 1 et le noyau de laplace a une variance 2 donc on divise par sqrt(2)
def compute_bandwidth(returns) :
    n=len(returns)
    return 1.06*compute_std(returns)*n**(-1/5)/math.sqrt(2)


#cdf of the laplace kernel k(x)=exp(-|x|)/2
#input : real number u
#output : integral of the kernel from minus infinity to u
def laplace_cdf(u) :
    #two cases depending on the sign of u
    if u<0 :
        return 0.5*math.exp(u)
    return 1-0.5*math.exp(-u)


#cdf of the returns estimated with the laplace kernel
#input : point x, list of returns, bandwidth h
#output : estimated value of the cdf in x
def kernel_cdf(x, returns, h) :
    total=0
    #add the kernel cdf of each observation
    for r in returns :
        total+=laplace_cdf((x-r)/h)
    return total/len(returns)


#non parametric var with the laplace kernel
#input : list of returns, confidence level alpha, bandwidth h
#output : var, that is minus the quantile 1-alpha of the returns
#the estimated cdf is increasing so we invert it by bisection
def compute_kernel_var(returns, alpha, h) :
    low=min(returns)-20*h #point where the cdf is almost 0
    high=max(returns)+20*h #point where the cdf is almost 1
    #bisection until the interval is very small
    while high-low>1e-10 :
        middle=(low+high)/2
        #on garde la moitie ou se trouve le quantile
        if kernel_cdf(middle, returns, h)<1-alpha :
            low=middle
        else :
            high=middle
    return -(low+high)/2


#proportion of returns that exceed the var threshold
#input : list of returns and var
#output : proportion of returns lower than -var
def compute_exceed_proportion(returns, var) :
    count=0
    #look at each return
    for r in returns :
        #on le compte s'il est sous le seuil
        if r<-var :
            count+=1
    return count/len(returns)


#main prg
alpha=0.99 #confidence level of the var, change it here
dates, prices=read_prices("data/natixis.csv")
years, returns=compute_returns(dates, prices)
train_returns=select_period(years, returns, 2015, 2016) #returns used to estimate the var
test_returns=select_period(years, returns, 2017, 2018) #rendements pour verifier la var
h=compute_bandwidth(train_returns)
var=compute_kernel_var(train_returns, alpha, h)
print("bandwidth h :", h)
print("var at level", alpha, ":", var)
print("proportion of returns 2017 2018 exceeding the var :", compute_exceed_proportion(test_returns, var))
