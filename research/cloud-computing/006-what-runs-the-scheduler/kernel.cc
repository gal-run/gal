// Same layers, packed triple keys and menus as the other two experiments.
#include <algorithm>
#include <chrono>
#include <iostream>
#include <unordered_map>
#include <vector>

struct Cost { int a,b,s; };
using Menu = std::vector<std::vector<Cost>>;

Menu menu(int m, int n) {
    Cost a{1,0,1}, b{0,1,1}, heavy{0,2,1};
    std::vector<Menu> options{{{a,b}}, {{a},{b}}, {{a,heavy},{{1,0,0}},{b}}};
    const auto &rows = options.at(m);
    Menu result;
    for (int i=0; i<n; ++i) result.push_back(rows.at(i%rows.size()));
    return result;
}

int solve(const Menu &jobs, Cost limit) {
    std::unordered_map<int,int> old{{0,0}};
    int best=0;
    for (const auto &choices: jobs) {
        std::unordered_map<int,int> next;
        next.reserve(2*old.size());
        for (auto [key,count]: old) {
            auto &base=next[key];
            base=std::max(count, base);
            int x=key>>16, y=(key>>8)&255, z=key&255;
            for (auto v: choices) {
                int a=x+v.a, b=y+v.b, s=z+v.s;
                if (a>limit.a || b>limit.b || s>limit.s) continue;
                int k=(a<<16)|(b<<8)|s;
                auto &saved=next[k];
                saved=std::max(count+1,saved);
                best=std::max(best,count+1);
            }
        }
        old=std::move(next);
    }
    return best;
}

int main() {
    using clock = std::chrono::steady_clock;
    int m,n;
    Cost room;
    while (std::cin >> m >> n >> room.a >> room.b >> room.s) {
        auto jobs=menu(m,n);
        auto start=clock::now();
        int count=solve(jobs,room);
        auto ns=std::chrono::duration_cast<std::chrono::nanoseconds>(clock::now()-start);
        std::cout << count << " " << ns.count() << "\n" << std::flush;
    }
}
