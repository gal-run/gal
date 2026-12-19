"""Install the charged rolling action's exact background in a pinned hi_class checkout.

The existing hi_class synchronous-gauge, fully dynamical perturbations, photon
hierarchy and recombination code are used without changing their equations.
"""
from pathlib import Path
import argparse
HEADER=r"""
/* Closed-form conserved charge solution in H0 density units. */
struct charged_track {double rho, pressure, braiding, kineticity;};
static struct charged_track charged_dust_track(struct background *pba, double a) {
  const double s=pba->parameters_2_smg[5], zf=pba->parameters_2_smg[6];
  const double C=2.0*(zf-s), L=pba->parameters_smg[0];
  const double g0=(pba->Omega0_b+pba->Omega0_cdm)/(1.0-s);
  const double mg=g0/(a*a*a), rad=(pba->Omega0_g+pba->Omega0_ur)/(a*a*a*a);
  const double fraction=mg/(mg-2.0*C*L);
  const double correction=rad*(2.0*C*L)/(mg-2.0*C*L);
  const double g=mg/L, h=sqrt(1.0+g+rad*fraction/L);
  const double t=(1.0+rad/(mg-2.0*C*L))/(1.0+h);
  const double z=s/(2.0*t)+C*t, bh=z/h;
  struct charged_track result;
  result.rho=(L+s*mg+correction)*pba->H0*pba->H0;
  result.pressure=(-L+correction*(1.0/3.0-fraction))*pba->H0*pba->H0;
  result.braiding=2.0*bh;
  result.kineticity=-3.0*bh*bh*g/C;
  return result;
}
"""
def replace_one(s,old,new):
    if s.count(old)!=1:raise ValueError('Unexpected pinned source structure: '+old[:70])
    return s.replace(old,new)
def install(root):
    p=root/'gravity_smg/gravity_models_smg.c';s=p.read_text()
    if 'struct charged_track {' in s:return
    loc=s.index('int gravity_models_get_back_par_smg(')
    s=s[:loc]+HEADER+'\n'+s[loc:]
    mark='  if (strcmp(string1,"propto_omega") == 0) {'
    select=r'''  if (strcmp(string1,"charged_dust") == 0) {
     pba->gravity_model_smg = propto_omega;
     pba->field_evolution_smg = _FALSE_;
     pba->M2_evolution_smg = _TRUE_;
     flag2=_TRUE_;
     pba->parameters_2_size_smg = 7;
     class_read_list_of_doubles("parameters_smg",pba->parameters_2_smg,pba->parameters_2_size_smg);
   }
'''
    s=replace_one(s,mark,select+'\n'+mark)
    mark='  if (pba->expansion_model_smg == lcdm){'
    s=replace_one(s,mark,'''  if (pba->gravity_model_smg == propto_omega && pba->parameters_2_size_smg == 7) {
    struct charged_track track=charged_dust_track(pba,a);
    pvecback[pba->index_bg_rho_smg]=track.rho;
    pvecback[pba->index_bg_p_smg]=track.pressure;
  }
  else '''+mark.strip())
    mark='  if (pba->gravity_model_smg == propto_omega) {'
    s=replace_one(s,mark,'''  if (pba->gravity_model_smg == propto_omega && pba->parameters_2_size_smg == 7) {
    struct charged_track track=charged_dust_track(pba,a);
    pvecback[pba->index_bg_kineticity_smg]=track.kineticity;
    pvecback[pba->index_bg_braiding_smg]=track.braiding;
    pvecback[pba->index_bg_tensor_excess_smg]=0.;
    pvecback[pba->index_bg_M2_running_smg]=0.;
    pvecback[pba->index_bg_delta_M2_smg]=0.;
    pvecback[pba->index_bg_M2_smg]=1.;
  }
  else '''+mark.strip())
    p.write_text(s)
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('checkout',type=Path)
    install(parser.parse_args().checkout)
