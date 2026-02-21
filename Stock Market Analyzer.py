#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <unistd.h>   // sleep()
#include <math.h>     // fabs()

// ===== Config =====
#define NUM_COMPANIES 5
#define NUM_YEARS 5
#define MAX_USERS 100
#define INITIAL_BALANCE 100000.0f

// ===== Data types =====
typedef struct {
    char name[50];
    char ticker[12];
    float yearlyPrice[NUM_YEARS];
    float currentPrice;
} Company;

typedef struct {
    char username[50];
    char password[20];
    float balance;
    int shares[NUM_COMPANIES];
} User;

// ===== Globals =====
Company companies[NUM_COMPANIES];
User users[MAX_USERS];
int userCount = 0;

// ===== Prototypes =====
void initCompanies();
void registerUser();
int loginUser();
void mainMenu(int idx);
void viewCompanies();
void buyShares(User *u);
void sellShares(User *u);
void viewPortfolio(User u);
void stockGraphs();
void smartAdvisor(User u);
void trendingStocks();
void saveReport(User u);
void updateUserFile();
void reloadUsers();
void simulateStockChanges();
void liveTicker();
void fetchLivePrices(); // Placeholder for real stock API

// ===== Main =====
int main() {
    srand(time(NULL));
    initCompanies();
    int choice;

    while(1) {
        printf("\n\033[1;36m=== Welcome to C Stock Simulator ===\033[0m\n");
        printf("1.Register  2.Login  3.Exit\nEnter choice: ");
        if(scanf("%d", &choice)!=1){ while(getchar()!='\n'); continue; }

        if(choice == 1) registerUser();
        else if(choice == 2) {
            int idx = loginUser();
            if(idx != -1) mainMenu(idx);
        }
        else if(choice == 3) break;
        else printf("\033[1;31mInvalid choice!\033[0m\n");
    }
    return 0;
}

// ===== Initialization =====
void initCompanies() {
    const char *names[NUM_COMPANIES] = {"Reliance","TCS","Infosys","HDFC Bank","ICICI Bank"};
    const char *tickers[NUM_COMPANIES] = {"RELIANCE","TCS","INFY","HDFCBANK","ICICIBANK"};
    float hist[NUM_COMPANIES][NUM_YEARS] = {
        {2200,2400,2800,3000,3200},
        {3500,3800,4200,4500,4700},
        {1700,1900,2100,2300,2500},
        {1500,1700,1900,2100,2300},
        {700,800,900,1000,1100}
    };

    for(int i=0;i<NUM_COMPANIES;i++) {
        strncpy(companies[i].name, names[i], sizeof(companies[i].name)-1);
        strncpy(companies[i].ticker, tickers[i], sizeof(companies[i].ticker)-1);
        for(int y=0;y<NUM_YEARS;y++)
            companies[i].yearlyPrice[y] = hist[i][y];
        companies[i].currentPrice = hist[i][NUM_YEARS-1];
    }
}

// ===== User management =====
void registerUser() {
    if(userCount >= MAX_USERS){ printf("User limit reached.\n"); return; }
    User u;
    printf("Username: "); scanf("%s", u.username);
    printf("Password: "); scanf("%s", u.password);
    u.balance = INITIAL_BALANCE;
    for(int i=0;i<NUM_COMPANIES;i++) u.shares[i]=0;

    users[userCount++] = u;
    updateUserFile();
    printf("\033[1;32mAccount created!\033[0m\n");
}

int loginUser() {
    char name[50], pass[20];
    printf("Username: "); scanf("%s", name);
    printf("Password: "); scanf("%s", pass);
    reloadUsers();

    for(int i=0;i<userCount;i++)
        if(strcmp(users[i].username,name)==0 && strcmp(users[i].password,pass)==0) {
            printf("\033[1;32mLogin successful!\033[0m\n");
            return i;
        }
    printf("\033[1;31mInvalid credentials!\033[0m\n");
    return -1;
}

// ===== Main menu =====
void mainMenu(int idx) {
    int ch;
    while(1) {
        printf("\n\033[1;36mHello %s! Balance: ₹%.2f\033[0m\n", users[idx].username, users[idx].balance);
        printf("1.View 2.Buy 3.Sell 4.Portfolio 5.Graphs 6.Advisor 7.Trending 8.Save 9.Logout 10.Live\nChoice: ");
        if(scanf("%d",&ch)!=1){ while(getchar()!='\n'); continue; }

        switch(ch) {
            case 1: viewCompanies(); break;
            case 2: buyShares(&users[idx]); break;
            case 3: sellShares(&users[idx]); break;
            case 4: viewPortfolio(users[idx]); break;
            case 5: stockGraphs(); break;
            case 6: smartAdvisor(users[idx]); break;
            case 7: trendingStocks(); break;
            case 8: saveReport(users[idx]); break;
            case 9: updateUserFile(); return;
            case 10: liveTicker(); break;
            default: printf("\033[1;31mInvalid!\033[0m\n");
        }
    }
}

// ===== Market actions =====
void viewCompanies() {
    printf("\n\033[1;34mAvailable Companies:\033[0m\n");
    for(int i=0;i<NUM_COMPANIES;i++)
        printf("%d. %-15s (%s) ₹%.2f\n", i+1, companies[i].name, companies[i].ticker, companies[i].currentPrice);
}

void buyShares(User *u) {
    viewCompanies();
    int c,q;
    printf("Company #: "); if(scanf("%d",&c)!=1) return;
    printf("Quantity: "); if(scanf("%d",&q)!=1) return;
    if(c<1 || c>NUM_COMPANIES || q<=0){ printf("\033[1;31mInvalid input!\033[0m\n"); return; }

    float cost = companies[c-1].currentPrice*q;
    if(cost>u->balance){ printf("\033[1;31mInsufficient funds!\033[0m\n"); return; }
    u->balance -= cost;
    u->shares[c-1] += q;
    updateUserFile();
    printf("\033[1;32mBought %d of %s for ₹%.2f\033[0m\n", q, companies[c-1].name, cost);
}

void sellShares(User *u) {
    viewPortfolio(*u);
    int c,q;
    printf("Company #: "); if(scanf("%d",&c)!=1) return;
    printf("Quantity: "); if(scanf("%d",&q)!=1) return;
    if(c<1 || c>NUM_COMPANIES || q<=0 || q>u->shares[c-1]){ printf("\033[1;31mInvalid!\033[0m\n"); return; }

    float rev = companies[c-1].currentPrice*q;
    u->balance += rev;
    u->shares[c-1] -= q;
    updateUserFile();
    printf("\033[1;32mSold %d of %s for ₹%.2f\033[0m\n", q, companies[c-1].name, rev);
}

void viewPortfolio(User u) {
    simulateStockChanges();
    reloadUsers();
    printf("\n%-15s %-8s %-10s\n", "Company","Shares","Value");
    float total=0;
    for(int i=0;i<NUM_COMPANIES;i++){
        float v = u.shares[i]*companies[i].currentPrice;
        total += v;
        printf("%-15s %-8d ₹%-10.2f\n", companies[i].name, u.shares[i], v);
    }
    float pl = total + u.balance - INITIAL_BALANCE;
    if(pl>=0) printf("\033[1;32mProfit: ₹%.2f\033[0m\n", pl);
    else printf("\033[1;31mLoss: ₹%.2f\033[0m\n", fabs(pl));
}

// ===== Graphs =====
void stockGraphs() {
    simulateStockChanges();
    char *col[NUM_COMPANIES] = {"\033[1;31m","\033[1;32m","\033[1;33m","\033[1;34m","\033[1;35m"};
    printf("\n\033[1;36m===== Stock Performance (Last %d Years) =====\033[0m\n", NUM_YEARS);

    for(int i=0;i<NUM_COMPANIES;i++){
        printf("%s%-12s\033[0m\n", col[i], companies[i].name);
        for(int y=0;y<NUM_YEARS;y++){
            int bars = (int)(companies[i].yearlyPrice[y]/100.0f);
            printf("Year %d: %s", y+1, col[i]);
            for(int b=0;b<bars;b++) putchar('|');
            printf("\033[0m  ₹%.0f\n", companies[i].yearlyPrice[y]);
        }
        putchar('\n');
    }
}

// ===== Advisor =====
void smartAdvisor(User u) {
    simulateStockChanges(); reloadUsers();
    printf("\n\033[1;36mSmart Advisor:\033[0m\n");
    for(int i=0;i<NUM_COMPANIES;i++){
        float sum3=0;
        for(int y=NUM_YEARS-3;y<NUM_YEARS;y++) sum3 += companies[i].yearlyPrice[y];
        float avg3 = sum3/3.0f;
        float trend = (companies[i].currentPrice-avg3)/avg3*100.0f;
        if(trend<-2.0f) printf("\033[1;32m%s: Consider BUY\033[0m\n", companies[i].name);
        else if(trend>5.0f) printf("\033[1;31m%s: Consider SELL\033[0m\n", companies[i].name);
        else printf("\033[1;33m%s: HOLD\033[0m\n", companies[i].name);
    }
    printf("\n\033[1;35mNote: Based on historical trends. Invest at your own risk.\033[0m\n");
}

// ===== Trending =====
void trendingStocks() {
    simulateStockChanges();
    printf("\n\033[1;36mTrending Stocks:\033[0m\n");
    for(int i=0;i<NUM_COMPANIES;i++){
        float change = ((companies[i].currentPrice - companies[i].yearlyPrice[NUM_YEARS-2])/companies[i].yearlyPrice[NUM_YEARS-2])*100.0f;
        if(change>5) printf("\033[1;32m%s: UP %.2f%%\033[0m\n", companies[i].name, change);
        else if(change<-5) printf("\033[1;31m%s: DOWN %.2f%%\033[0m\n", companies[i].name, change);
        else printf("\033[1;33m%s: STABLE %.2f%%\033[0m\n", companies[i].name, change);
    }
}

// ===== Persistence =====
void saveReport(User u) {
    char fname[80];
    sprintf(fname,"portfolio_%s.txt", u.username);
    FILE *f=fopen(fname,"w");
    if(!f){ printf("File error.\n"); return; }
    fprintf(f,"Portfolio for %s\n", u.username);
    for(int i=0;i<NUM_COMPANIES;i++)
        fprintf(f,"%s: %d shares (₹%.2f)\n", companies[i].name, u.shares[i], u.shares[i]*companies[i].currentPrice);
    fprintf(f,"Balance: ₹%.2f\n", u.balance);
    fclose(f);
    printf("\033[1;32mSaved to %s\033[0m\n", fname);
}

void updateUserFile() {
    FILE *f=fopen("users.txt","w");
    if(!f) return;
    for(int i=0;i<userCount;i++){
        fprintf(f,"%s %s %.2f ", users[i].username, users[i].password, users[i].balance);
        for(int j=0;j<NUM_COMPANIES;j++) fprintf(f,"%d ", users[i].shares[j]);
        fprintf(f,"\n");
    }
    fclose(f);
}

void reloadUsers() {
    FILE *f=fopen("users.txt","r");
    if(!f) return;
    userCount=0;
    while(fscanf(f,"%49s %19s %f", users[userCount].username, users[userCount].password, &users[userCount].balance)==3){
        for(int j=0;j<NUM_COMPANIES;j++) fscanf(f,"%d",&users[userCount].shares[j]);
        userCount++; if(userCount>=MAX_USERS) break;
    }
    fclose(f);
}

// ===== Market simulation & live ticker =====
void simulateStockChanges() {
    for(int i=0;i<NUM_COMPANIES;i++){
        float pct = (rand()%21 - 10); // -10% to +10%
        companies[i].currentPrice = companies[i].yearlyPrice[NUM_YEARS-1]*(1.0f + pct/100.0f);
    }
}

void liveTicker() {
    char *col[NUM_COMPANIES] = {"\033[1;31m","\033[1;32m","\033[1;33m","\033[1;34m","\033[1;35m"};
    while(1){
        simulateStockChanges();
        printf("\033[2J\033[H\033[1;36m=== Live Stock Prices ===\033[0m\n\n");
        for(int i=0;i<NUM_COMPANIES;i++)
            printf("%s%-15s ₹%.2f\033[0m\n", col[i], companies[i].name, companies[i].currentPrice);
        printf("\n\033[1;36mCtrl+C to exit live ticker\033[0m\n");
        sleep(3);
    }
}

// ===== Placeholder for real API =====
void fetchLivePrices() {
    // Example: Use libcurl + JSON parser to fetch real prices
    // Update companies[i].currentPrice with live value
}