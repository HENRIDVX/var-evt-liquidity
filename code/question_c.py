import math


#read the natixis file and give the prices
#input : path of the csv file
#output : list of prices in the order of the file
def read_prices(path) :
    prices=[]
    file=open(path, "r")
    lines=file.read().splitlines() #all the lines of the file
    file.close()
    #go through the lines without the header
    for line in lines[1:] :
        #skip the empty lines
        if line.strip()=="" :
            continue
        prices.append(float(line.split(";")[1])) #le prix est apres le ;
    return prices


#compute the daily returns
#input : list of prices
#output : list of arithmetic returns p_t/p_t-1-1
def compute_returns(prices) :
    returns=[]
    #boucle sur tous les jours sauf le premier
    for i in range(1, len(prices)) :
        returns.append(prices[i]/prices[i-1]-1)
    return returns


#pickands estimator of the gev param xi
#input : sorted list of values (increasing), number k
#output : estimated xi
#we need 4k smaller than n to have the three order statistics
def pickands_xi(sorted_values, k) :
    n=len(sorted_values)
    x1=sorted_values[n-k] #statistique d'ordre x_(n-k+1:n)
    x2=sorted_values[n-2*k] #order statistic x_(n-2k+1:n)
    x3=sorted_values[n-4*k] #statistique d'ordre x_(n-4k+1:n)
    return math.log((x1-x2)/(x2-x3))/math.log(2)


#gev params of one tail with the pickands estimator
#input : list of values (gains or losses), min and max of k, central k0
#output : xi, scale a and location b of the gev, and the list of xi for each k
#xi is the mean of the pickands estimator for k between k_min and k_max
#a and b come from the course formula of the evt var, with k0
def estimate_gev(values, k_min, k_max, k0) :
    sorted_values=sorted(values)
    n=len(sorted_values)
    xi_list=[]
    #pickands estimator for each k of the range
    for k in range(k_min, k_max+1) :
        xi_list.append(pickands_xi(sorted_values, k))
    xi=sum(xi_list)/len(xi_list)
    b=sorted_values[n-k0] #location, x_(n-k0+1:n)
    a=xi*(sorted_values[n-k0]-sorted_values[n-2*k0])/(1-2**(-xi)) #echelle
    return xi, a, b, xi_list


#extremal index with the runs declustering
#input : list of values in the time order, threshold u, run length r
#output : estimated extremal index theta
#an exceedance closes a cluster if the r next values are all under u
def runs_extremal_index(values, u, r) :
    n=len(values)
    n_clusters=0
    n_exceed=0
    #look at each time where the r next values exist
    for i in range(n-r) :
        #only the values above the threshold matter
        if values[i]>u :
            n_exceed+=1
            #end of a cluster if no exceedance in the next r days
            if max(values[i+1:i+1+r])<=u :
                n_clusters+=1
    return n_clusters/n_exceed


#main prg
k_min=20 #NDA : pickands change beaucoup avec k, on fait la moyenne pour k entre 20 et 80 (k/n entre 2% et 8%)
k_max=80
k0=50 #central k for the scale and the location
k_u=30 #NDA : seuil = 30e plus grande valeur (environ 3% des jours), assez haut et avec assez de depassements
r=5 #NDA : run de 5 jours, soit une semaine de bourse
prices=read_prices("data/natixis.csv")
returns=compute_returns(prices)
losses=[]
#losses are minus the returns, so the left tail becomes a right tail
for x in returns :
    losses.append(-x)
#same work for the two tails
for name, values in [["gains",returns],["losses",losses]] :
    xi, a, b, xi_list=estimate_gev(values, k_min, k_max, k0)
    #show xi for some k to see that pickands is not stable
    for k in range(k_min, k_max+1, 10) :
        print(name, ": k =", k, ", xi =", xi_list[k-k_min])
    n_positive=0
    #count the k where xi is positive
    for v in xi_list :
        #positive xi means a heavy tail
        if v>0 :
            n_positive+=1
    print(name, ": xi is positive for", n_positive, "values of k out of", len(xi_list))
    u=sorted(values)[len(values)-k_u] #seuil du declustering
    theta=runs_extremal_index(values, u, r)
    print(name, ": xi =", xi, ", a =", a, ", b =", b)
    print(name, ": threshold u =", u, ", extremal index =", theta)
