"""Near the measured turnaround radius, test whether regular growing initial data bring the material shell to rest."""
import json,numpy as np
from core_initial import V,read,write,witness
from core_sphere import Core
def main():
    data=json.loads((V/'inputs/core-local-group.json').read_bytes());radius=data['radius_Mpc'];hs=witness(2e-8)['reference_Hstar_per_Mpc'];c=data['speed_of_light_km_s']
    q=witness(2e-8);rows=[]
    class Snapshot(Core):
        def rate(self,Y,diag=False):
            val=super().rate(Y,diag)
            if diag:self.final=val
            return val
    for n,mode in [(128,'constrained'),(256,'free'),(512,'constrained')]:
        for factor in (.85,1.3,1.75,2.5):
            for amp in (0.,40.,80.,120.,155.,180.,240.):
                core=Snapshot(n,hs*radius*factor,2e-8,q['mu'],q['curvature_over_Hstar2']*amp,scheme=mode,dt=.003)
                r=core.run(1.);v=core.final;R=v['R'];u=v['tilt_u'];W=np.hypot(1,u);gamma=v['Rp']/v['A']
                vphi=v['hperp']*R*c;vd=(W*v['hperp']*R+u*gamma)*c;targets=radius+data['radius_sigma_Mpc']*np.array([-1.,0,1.])
                row=dict(n=n,scheme=mode,initial_L_over_observed_R=factor,curvature_multiple=amp,status=r['status'],last_external_a=r['last']['a'],
                         radius_Mpc=targets.tolist(),velocity_km_s=None,scalar_velocity_km_s=None,max_relative_km_s=float(max(abs(u/W))*c),max_H=r['last']['max_Hsub'])
                if r['status']=='end':
                    assert R[0]<min(targets)*hs and R[-1]>max(targets)*hs
                    row.update(velocity_km_s=np.interp(targets*hs,R,vd).tolist(),scalar_velocity_km_s=np.interp(targets*hs,R,vphi).tolist())
                rows.append(row)
    keep=[a for a in rows if a['velocity_km_s'] and a['n']==512];small=min(keep,key=lambda a:a['velocity_km_s'][1]);print('HALO',len(rows),len(keep),small,flush=True)
    write('halo',dict(rows=rows,minimum_sampled_at_measured_radius=small,scope='predefined nearby growing compensated models, amplitudes and sizes; no universal or multistream exclusion'))
if __name__=='__main__':main()
