// Inputs are unit mesh normals and five independent uniform variates.
// Local view is (0,0,1). Sample a 50/50 cosine and GGX NDF mixture.
// The directional light is sampled uniformly over a cone about world +Y.
const float pi=3.14159265359f, a2=.16f, kd=.55f;
float u=x[4*n+i], phi=2.f*pi*x[5*n+i];
float z=sqrt(1.f-u);
if (x[3*n+i]<.5f) {
    float h2=(1.f-u)/(1.f+(a2-1.f)*u);
    z=2.f*h2-1.f;
}
float r=sqrt(max(0.f,1.f-z*z));
float l=1.f-.1f*x[6*n+i], az=2.f*pi*x[7*n+i];
float nl=x[n+i]*l+sqrt(max(0.f,1.f-l*l))*(x[i]*cos(az)+x[2*n+i]*sin(az));
y[i]=r*cos(phi);
y[n+i]=r*sin(phi);
y[2*n+i]=z;
for (int k=0;k<2;k++) {
    float c=max(0.f,k==0 ? z : nl);
    float h2=.5f*(1.f+c);
    float t=1.f+(a2-1.f)*h2;
    float D=a2/(pi*t*t);
    float f=1.f-sqrt(h2);
    float F=.04f+.96f*f*f*f*f*f;
    float value=kd/pi+F*D/(2.f*(c+sqrt(a2+(1.f-a2)*c*c)));
    if (k==0) {
        y[3*n+i]=c>0.f ? value : 0.f;
        y[4*n+i]=c>0.f ? .5f*(c/pi+.25f*D) : 0.f;
    } else {
        y[5*n+i]=value*c*(.2f*pi);
    }
}
