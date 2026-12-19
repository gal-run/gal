// A regulated FLRW past cone containing a free complex scalar and conserved matter.
// Units: H_unit = 1, gravitational densities include 8 pi G / 3.
// Angular volume 4 pi and the scalar rest-mass unit m are divided out of actions.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdlib>
#include <iomanip>
#include <iostream>
#include <stdexcept>
#include <string>

struct Parameters {
    double mass, eccentricity, vacuum, cut, k, baryons, cold, radiation;
    int panels;
    bool york;
};

template <size_t N, class Rhs>
void rk4(std::array<double,N>& y, double x, double step, const Rhs& rhs) {
    auto a=rhs(x,y), t=y;
    for (size_t j=0;j<N;++j) t[j]=y[j]+step*a[j]/2;
    auto b=rhs(x+step/2,t);
    for (size_t j=0;j<N;++j) t[j]=y[j]+step*b[j]/2;
    auto c=rhs(x+step/2,t);
    for (size_t j=0;j<N;++j) t[j]=y[j]+step*c[j];
    auto d=rhs(x+step,t);
    for (size_t j=0;j<N;++j) y[j]+=step*(a[j]+2*b[j]+2*c[j]+d[j])/6;
}

enum Index { A, XR, XI, YR, YI, DA, DXR, DXI, DYR, DYI,
             S_RAW, S_CHARGE, S_POLAR, S_CLOCK, S_WORLD, METRIC, FACE, ANGULAR_FACE,
             D_WORLD, D_CLOCK, END_ANGLE, S_CLOCK_SHELL, MAX_SIZE };
using State=std::array<double,MAX_SIZE>;

double norm(double x,double y) {return x*x+y*y;}
double friedmann(const Parameters& p,double a,double xx,double yy,double L) {
    const double a2=a*a;
    return p.radiation+p.baryons*a-p.k*a2+L*a2*a2
         +p.cold*(yy/a2+a2*a2*xx)/2;
}
struct Shell {double area,volume;};
Shell radial(double r,double k) {
    const double x=k*r*r, z=std::sqrt(std::abs(k))*r;
    const double s=k>0 ? std::sin(z)/std::sqrt(k) : (k<0 ? std::sinh(z)/std::sqrt(-k) : r);
    double v;
    if (std::abs(x)<.001) v=r*r*r*(1./3-x/15+2*x*x/315-x*x*x/2835);
    else v=(r-s*(k>0?std::cos(z):std::cosh(z)))/(2*k);
    return {s*s,v};
}

State initial(const Parameters& p,double L) {
    State s{};
    const double e=p.eccentricity, scale=std::sqrt(1+e*e), a0=p.cut;
    s[XR]=(1+e)/(scale*std::pow(a0,1.5));
    s[YI]=(1-e)*std::pow(a0,1.5)/scale;
    const double xx=s[XR]*s[XR], yy=s[YI]*s[YI];
    const double H2=friedmann(p,a0,xx,yy,p.vacuum)/std::pow(a0,4);
    double a=a0;
    if (p.york) {
        for (int j=0;j<6;++j) {
            const double residual=friedmann(p,a,xx,yy,L)/std::pow(a,4)-H2;
            const double slope=-4*p.radiation/std::pow(a,5)-3*p.baryons/std::pow(a,4)
                             +2*p.k/std::pow(a,3)-3*p.cold*yy/std::pow(a,7);
            a-=residual/slope;
        }
        s[DA]=-1/(-4*p.radiation/std::pow(a,5)-3*p.baryons/std::pow(a,4)
                       +2*p.k/std::pow(a,3)-3*p.cold*yy/std::pow(a,7));
    }
    s[A]=a;
    return s;
}

double observer_depth(const Parameters& p) {
    // Normalize the reference observer at a=1. All its neighboring histories share this T.
    const State s=initial(p,p.vacuum);
    std::array<double,5> h={s[XR],s[XI],s[YR],s[YI],0};
    const auto rhs=[&](double a,const std::array<double,5>& h) {
        const double a2=a*a, inv=1/std::sqrt(friedmann(p,a,norm(h[0],h[1]),norm(h[2],h[3]),p.vacuum));
        return std::array<double,5>{p.mass*inv*h[2]/a2,p.mass*inv*h[3]/a2,
                    -p.mass*inv*a2*a2*h[0],-p.mass*inv*a2*a2*h[1],inv};
    };
    const double step=(1-p.cut)/p.panels;
    for (int i=0;i<p.panels;++i) rk4(h,p.cut+i*step,step,rhs);
    return h[4];
}

struct Run { State s; double charge_error,minimum_tangent,initial_scale; };
Run evolve(const Parameters& p,double L,double T) {
    State s=initial(p,L);
    const double initial_scale=s[A], Q=s[XR]*s[YI]-s[XI]*s[YR], step=T/p.panels;
    double charge_error=0, minimum_tangent=s[DA];
    const auto rhs=[&](double u,const State& v) {
        State d{};
        const double a=v[A],a2=a*a,a3=a2*a,a4=a2*a2,z=v[DA],m=p.mass;
        const double xx=norm(v[XR],v[XI]), yy=norm(v[YR],v[YI]);
        const double xdx=v[XR]*v[DXR]+v[XI]*v[DXI], ydy=v[YR]*v[DYR]+v[YI]*v[DYI];
        const double xy=v[XR]*v[YR]+v[XI]*v[YI], current=v[XR]*v[YI]-v[XI]*v[YR];
        const double Fa=p.baryons-2*p.k*a+4*L*a3+p.cold*(-yy/a3+2*a3*xx);
        d[A]=std::sqrt(friedmann(p,a,xx,yy,L));
        d[DA]=(a4+Fa*z+p.cold*(ydy/a2+a4*xdx))/(2*d[A]);
        for (int j=0;j<2;++j) {
            d[XR+j]=m*v[YR+j]/a2;
            d[YR+j]=-m*a4*v[XR+j];
            d[DXR+j]=m*(v[DYR+j]/a2-2*v[YR+j]*z/a3);
            d[DYR+j]=-m*(a4*v[DXR+j]+4*a3*z*v[XR+j]);
        }
        const auto sh=radial(T-u,p.k);
        const double raw=(yy/a2-a4*xx)/2;
        const double clock=Q*current/(a2*xx);
        // Equivalent fixed-charge Routhian in polar amplitude, using its radial velocity.
        const double polar=(xy*xy-Q*Q)/(2*a2*xx)-a4*xx/2;
        d[S_RAW]=sh.volume*raw;
        d[S_CHARGE]=sh.volume*(raw-clock);
        d[S_POLAR]=sh.volume*polar;
        d[S_CLOCK]=sh.volume*clock;
        d[S_WORLD]=sh.volume*a;
        d[D_WORLD]=sh.volume*z;
        // Constant conserved charge is held under this variation.
        d[D_CLOCK]=-sh.volume*2*Q*Q/(a2*xx)*(z/a+xdx/xx);
        d[METRIC]=sh.volume*(yy/a3-2*a3*xx)*z;
        d[FACE]=sh.area*(v[YR]*v[DXR]+v[YI]*v[DXI])/m;
        d[ANGULAR_FACE]=sh.area*Q*(v[XR]*v[DXI]-v[XI]*v[DXR])/(m*xx);
        // Independent shell endpoint count, integrating the accumulated phase reading.
        d[END_ANGLE]=current/(a2*xx);
        d[S_CLOCK_SHELL]=sh.area*Q*v[END_ANGLE];
        return d;
    };
    for (int i=0;i<p.panels;++i) {
        rk4(s,i*step,step,rhs);
        charge_error=std::max(charge_error,std::abs(s[XR]*s[YI]-s[XI]*s[YR]-Q));
        minimum_tangent=std::min(minimum_tangent,s[DA]);
    }
    if (!(std::isfinite(s[S_CHARGE]) && s[A]>0 && s[D_WORLD]>0)) throw std::runtime_error("invalid history");
    return {s,charge_error,minimum_tangent,initial_scale};
}

int main(int argc,char** argv) {
    if (argc!=12 && argc!=13) {std::cerr<<"mass e L cut K B C R panels york deltaL [initial mass radians]\n";return 2;}
    Parameters p{std::stod(argv[1]),std::stod(argv[2]),std::stod(argv[3]),std::stod(argv[4]),
                 std::stod(argv[5]),std::stod(argv[6]),std::stod(argv[7]),std::stod(argv[8]),
                 std::stoi(argv[9]),std::stoi(argv[10])!=0};
    const double offset=std::stod(argv[11]),T=(argc==13 ? std::stod(argv[12])/(p.mass*p.cut) : observer_depth(p));
    const Run run=evolve(p,p.vacuum+offset,T);
    std::cout<<std::setprecision(17);
    for (auto v:run.s) std::cout<<v<<" ";
    std::cout<<T<<" "<<run.charge_error<<" "<<run.minimum_tangent<<" "<<run.initial_scale<<"\n";
}
