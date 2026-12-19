"""Enable a full native transfer-function export at a list of requested redshifts.

The file is native endian and is consumed by primordial_grid.py on the same host.
The shipped NPZ uses Numpy's portable array encoding. No default is changed.
"""
from pathlib import Path
import sys
def install(src):
    p=src/'source/perturbations.c'
    source=p.read_text()
    opening='    if ((ppt->gauge == synchronous) && (ppt->get_perturbations_in_current_gauge == _FALSE_)) {'
    left='      /* metric perturbations (not only _smg) */'
    right='      /* density and velocity perturbations (comment out if you wish to keep synchronous variables) */'
    if opening+'\n\n'+left in source:
        i=source.index(opening+'\n\n'+left);j=source.index(right,i)
        source=source[:i]+source[i:j].replace(opening,'    if (ppt->gauge == synchronous) {')+'    }\n'+opening+'\n'+source[j:]
        p.write_text(source)
    path=src/'source/output.c'
    s=path.read_text()
    if 'COSMOS_ISW_REDSHIFTS' in s:return
    target='  size_data = number_of_titles*ppt->k_size[index_md];'
    assert s.count(target)==1
    extra=r'''
  const char *grid_path=getenv("COSMOS_ISW_REDSHIFTS");
  if (grid_path && index_md==ppt->index_md_scalars) {
    FILE *rz=fopen(grid_path,"r"), *out_grid;
    class_test(rz==NULL,pop->error_message,"Cannot open redshift mesh");
    int n=ppt->k_size[index_md], tp[3]={ppt->index_tp_phi,ppt->index_tp_psi,ppt->index_tp_delta_m};
    class_test(!ppt->has_source_phi || !ppt->has_source_psi || !ppt->has_source_delta_m,
               pop->error_message,"Requested phi,psi,delta_m must be active");
    snprintf(file_name,sizeof(file_name),"%sweyl-grid.bin",pop->root);
    out_grid=fopen(file_name,"wb");
    class_test(out_grid==NULL,pop->error_message,"Cannot write transfer grid");
    double *row, tau, zrow;
    class_alloc(row,sizeof(double)*n,pop->error_message);
    class_test(fwrite(&n,sizeof(n),1,out_grid)!=1 || fwrite(ppt->k[index_md],sizeof(double),n,out_grid)!=(size_t)n,
               pop->error_message,"Cannot write wave-number mesh");
    while (fscanf(rz,"%lf",&zrow)==1) {
      class_call(background_tau_of_z(pba,zrow,&tau),pba->error_message,pop->error_message);
      class_test(fwrite(&zrow,sizeof(double),1,out_grid)!=1 || fwrite(&tau,sizeof(double),1,out_grid)!=1,
                 pop->error_message,"Cannot write time coordinate");
      for (int i=0;i<3;i++) {
        class_call(perturbations_sources_at_tau(ppt,index_md,0,tp[i],tau,row),ppt->error_message,pop->error_message);
        class_test(fwrite(row,sizeof(double),n,out_grid)!=(size_t)n,pop->error_message,"Cannot write transfer");
      }
    }
    free(row);fclose(rz);
    class_test(fclose(out_grid),pop->error_message,"Cannot finish transfer grid");
  }
'''
    path.write_text(s.replace(target,target+extra))
if __name__=='__main__':install(Path(sys.argv[1]))
