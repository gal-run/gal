"""Add a conserved-charge primordial mode and opt-in CMB x counts to the pinned hi_class code.

The finite-waves background installer must already have been applied. Existing
initial conditions and default temperature-count behavior are preserved.
"""
from pathlib import Path
import sys
def swap(p,old,new):
    s=p.read_text()
    if new in s:return
    if s.count(old)!=1:raise ValueError(str(p)+' missing unique '+old[:55])
    p.write_text(s.replace(old,new))
def main(vendor):
    p=vendor/'include/perturbations.h'
    swap(p,'kin_only, gravitating_attr, ext_field_attr};','kin_only, gravitating_attr, ext_field_attr, charge_regular};')
    old='enum pert_possible_initial_conditions pert_initial_conditions_smg;'
    swap(p,old,old+'\n  double primordial_charge_entropy_smg;\n  int output_temperature_counts;')
    p=vendor/'gravity_smg/input_smg.c'
    old='  else if (strcmp(string1,"kin_only") == 0) {'
    swap(p,old,'''  else if (strcmp(string1,"charge_regular") == 0) {
    ppt->pert_initial_conditions_smg = charge_regular;
    class_read_double("primordial_charge_entropy_smg",ppt->primordial_charge_entropy_smg);
  }
'''+old)
    old='  ppt->pert_initial_conditions_smg = ext_field_attr; /* default IC'
    swap(p,old,'  ppt->primordial_charge_entropy_smg=0.;\n'+old)
    p=vendor/'source/input.c';old='  ppt->k_output_values_num=0;'
    swap(p,old,'  ppt->output_temperature_counts=0;\n'+old)
    old='  class_call(parser_read_list_of_doubles(pfc,"k_output_values"'
    swap(p,old,'  class_read_int("output_temperature_counts",ppt->output_temperature_counts);\n'+old)
    p=vendor/'source/harmonic.c';s=p.read_text()
    marker='    /* the computation of C_l^Td would require'
    start=s.index(marker) if marker in s else s.index('    /* Opt-in temperature x counts.')
    end=s.index('    if ((ppt->has_cl_cmb_lensing_potential',start)
    p.write_text(s[:start]+'''    /* Opt-in temperature x counts. Validate radial and Fourier sampling independently. */
    if (ppt->output_temperature_counts && ppt->has_cl_cmb_temperature && ppt->has_cl_number_count && ppt->has_scalars) {
      phr->has_td = _TRUE_;
      phr->index_ct_td = index_ct;
      index_ct += phr->d_size;
    } else {
      phr->has_td = _FALSE_;
    }

'''+s[end:])
    p=vendor/'gravity_smg/perturbations_smg.c';old='    if (ppt->pert_initial_conditions_smg == single_clock) {'
    swap(p,old,r'''    if (ppt->pert_initial_conditions_smg == charge_regular) {
      class_test(pba->parameters_2_size_smg != 7 || pba->gravity_model_smg != propto_omega,
                 ppt->error_message,"charge_regular requires the charged_dust background");
      const double s=pba->parameters_2_smg[5], e=2*(s-pba->parameters_2_smg[6]);
      const double L=pba->parameters_smg[0], J0=(pba->Omega0_b+pba->Omega0_cdm)/((1-s)*L);
      const double r0=(pba->Omega0_g+pba->Omega0_ur)/L;
      const double h=H/(pba->H0*sqrt(L)), j=J0/(a*a*a), t=(h-1)/j;
      const double invA=2*e*t*t/(s/2-e*t*t);
      const double charge=ppt->primordial_charge_entropy_smg*ppr->curvature_ini;
      const double iso_h=s*J0/r0*a*charge;
      const double h_ad=-1.5*ppw->pv->y[ppw->pv->index_pt_delta_g];
      const double p_ad=-(5./36.)*h_ad*invA, p_iso=charge*invA/4.;
      const double vel=-k*k*iso_h/(12*a*H)*pow(k/(a*H),0); /* conformal theta */
      if (charge!=0.) {
        ppw->pv->y[ppw->pv->index_pt_delta_g]-=2*iso_h/3.;
        ppw->pv->y[ppw->pv->index_pt_delta_b]-=iso_h/2.;
        ppw->pv->y[ppw->pv->index_pt_delta_cdm]-=iso_h/2.;
        ppw->pv->y[ppw->pv->index_pt_theta_g]+=vel;
        ppw->pv->y[ppw->pv->index_pt_theta_b]+=vel;
        delta_ur-=2*iso_h/3.; theta_ur+=vel; eta-=iso_h/6.;
      }
      /* The stored velocity is -delta_phi/phi'(conformal); p=H delta_phi/phidot. */
      ppw->pv->y[ppw->pv->index_pt_x_smg]=-(p_ad+p_iso)/(a*H);
      ppw->pv->y[ppw->pv->index_pt_x_prime_smg]=-5*p_ad-3*p_iso;
    }
'''.replace('*pow(k/(a*H),0)','')+old)
if __name__=='__main__':main(Path(sys.argv[1]))
