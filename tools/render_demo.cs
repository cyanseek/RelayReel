// Last Star Train. Original vector animation and synthesized score.
// Render with the Windows .NET Framework compiler and FFmpeg. See site/demo/README.md.
using System;
using System.IO;
using System.Drawing;
using System.Drawing.Imaging;
using System.Drawing.Drawing2D;
using System.Diagnostics;
using System.Globalization;
using System.Runtime.InteropServices;
using System.Text.RegularExpressions;
using System.Collections.Generic;


public class Reel {
    const int W=1280,H=720;
    static Graphics g;
    static double t;
    static float Sin(double a){return (float)Math.Sin(a);}
    static float Cos(double a){return (float)Math.Cos(a);}
    static float S(double a){float f=(float)Math.Max(0,Math.Min(1,a));return f*f*(3-2*f);}
    static Color C(string s){return Color.FromArgb(Convert.ToInt32((s.Length==6?"ff":"")+s,16));}
    static SolidBrush B(string s){return new SolidBrush(C(s));}
    static void Rect(string c,float x,float y,float w,float h){using(var b=B(c))g.FillRectangle(b,x,y,w,h);}
    static void Grad(float y,float h,string c,string d){
        using(var b=new LinearGradientBrush(new PointF(0,y),new PointF(0,y+h),C(c),C(d))){b.WrapMode=WrapMode.TileFlipXY;g.FillRectangle(b,-400,y,2100,h);}
    }
    static void Dot(string c,float x,float y,float r,float h=0){
        if(h==0)h=r; using(var b=B(c))g.FillEllipse(b,x-r,y-h,r*2,h*2);
    }
    static void Ray(string c,float w,float x,float y,float a,float b){
        using(var p=new Pen(C(c),w)){p.StartCap=p.EndCap=LineCap.Round;g.DrawLine(p,x,y,a,b);}
    }
    static void Glow(string c,float x,float y,float r,float ratio=1){
        var color=C(c);
        for(int i=30;i>=1;i--){
            float q=i/30f;
            using(var b=new SolidBrush(Color.FromArgb((int)(color.A*(1-q)*.071f),color)))
                g.FillEllipse(b,x-r*q,y-r*q*ratio,2*r*q,2*r*q*ratio);
        }
    }
    static Dictionary<string,GraphicsPath> paths=new Dictionary<string,GraphicsPath>();
    static void P(string c,string points,float w=0){
        GraphicsPath path;
        if(!paths.TryGetValue(points,out path)){
            path=new GraphicsPath();
            var a=Regex.Split(points,"[ ,]+");int i=0;
            Func<float> n=()=>float.Parse(a[i++],CultureInfo.InvariantCulture);
            float x=n(),y=n();
            while(i<a.Length){
                if(a[i]=="C"){i++;float m=n(),k=n(),b=n(),d=n();path.AddBezier(x,y,m,k,b,d,x=n(),y=n());}
                else path.AddLine(x,y,x=n(),y=n());
            }
            paths.Add(points,path);
        }
        if(w>0){using(var pen=new Pen(C(c),w)){pen.LineJoin=LineJoin.Round;g.DrawPath(pen,path);}}
        else using(var b=B(c))g.FillPath(b,path);
    }
    static GraphicsState At(float x,float y,float scale=1,float angle=0){
        var ret=g.Save();g.TranslateTransform(x,y);g.RotateTransform(angle);g.ScaleTransform(scale,scale);return ret;
    }
    static void Star(float x,float y,float r,string c){
        Ray(c,1,x-r,y,x+r,y);Ray(c,1,x,y-r*1.65f,x,y+r*1.65f);Dot(c,x,y,r*.27f);
    }
    static void Sky(float dx){
        Grad(-10,310,"0b143b","2352a4");Grad(299,205,"2352a4","cb8eb0");Grad(503,230,"cb8eb0","282754");
        var r=new Random(8);
        for(int i=0;i<260;i++){
            float x=r.Next(1500)-dx*.015f,y=r.Next(380);
            float b=.65f+.38f*Sin(t*3+i);
            if(i%17==0)Star(x,y,b*5,"effaf8");
            else Dot(i%3==0?"95bde5":"defbff",x,y,b*r.Next(6,16)/10);
        }
        float mx=931-dx*.026f;
        Glow("607bdaff",mx,164,245);
        Dot("fff2cb",mx,164,71);
        Dot("fff8e2",mx-2,161,67);
        Dot("39edc196",mx+18,127,17);
        Dot("25edc196",mx+30,150,9);
        Dot("35edc196",mx-36,185,14);
        for(int i=0;i<24;i++){
            float x=r.Next(-330,1640)-dx*.07f,y=r.Next(178,475);
            var sc=At(x,y,.35f+.08f*r.Next(10),-5);
            P(i%2==0?"455ac1fa":"3ef3a9b4","0 0 C 78 -1 116 -18 140 -12 C 190 -12 198 -29 246 -14 386 -7 202 -3");
            g.Restore(sc);
        }
        for(int layer=0;layer<3;layer++){
            float x=-50-dx*(.11f+layer*.16f);
            while(x<1360){
                int w=r.Next(21,74);
                int y=r.Next(325+layer*76,469+layer*57);
                string shade=new[]{"3b5795","213970","12264a"}[layer];
                Rect(shade,x,y,w,760-y);Rect("32f2b3ae",x,y,3,746-y);
                if(r.Next(4)==0){
                    Rect(shade,x+8,y-16,15,18);Ray(shade,2,x+12,y,x+12,y-59);
                    Dot("ff8768",x+12,y-59,1.5f);
                }
                for(int a=5;a<w-6;a+=9)for(int k=y+8;k<650;k+=14){
                    if(r.Next(5)==1)Rect(r.Next(2)==0?"8ce4ff":"ffcc90",x+a,k,4,6);
                }
                x+=w+r.Next(-3,5);
            }
        }
    }
    static void Plane(float x,float y,float size,float angle){
        var a=At(x,y,size,angle);
        Glow("62ff9d42",30,0,150);
        P("ffbd56","-70 -42 122 0 -27 13");
        P("be2940","-27 13 -39 49 122 0");
        P("ff5737","-50 28 122 0 -9 57");
        P("ffe8a2","-70 -42 -57 -36 122 0");
        Ray("ffbf66",2,-50,28,122,0);
        Star(1,33,6,"fff8c9");
        g.Restore(a);
    }
    static void Signal(float x){
        Rect("0b1736",x,72,15,675);Rect("132c51",x,74,5,670);
        Ray("111936",6,x-84,110,x+56,110);Ray("111936",4,x-80,110,x,185);
        Rect("171f40",x-77,87,8,24);Dot("ff916f",x-74,87,4);
    }
    static void Girl(float x,float y,float size,float lift,float extension){
        var a=At(x,y,size);
        float breeze=Sin(t*5);
        // Hair, coat, collar and scarf are separate wind-driven shapes.
        var hair=At(-45,-4,1,4*breeze);
        P("111831","28 -25 C -39 -71 -69 2 -145 16 C -124 20 -120 18 -96 16 C -129 37 -178 41 -202 34 C -142 92 -70 34 -40 39 C -52 47 -70 50 -77 50 C -18 58 21 30 28 -25");
        P("324a7c","1 -18 C -43 -44 -79 10 -128 15 C -79 15 -56 -24 1 -18");
        g.Restore(hair);
        P("121f42","-63 98 C -24 69 9 75 27 124 26 217 56 316 -142 316 -95 194");
        P("27467c","-11 89 C 29 104 -1 189 45 301 -35 298 -46 130");
        P("f2a781","-42 33 -31 84 -3 98 0 60");
        P("ffd6a3","-62 13 C -75 -31 21 -57 37 -8 39 9 49 20 40 24 C 36 46 35 54 22 55 -18 51 -52 36");
        P("131933","-62 48 C -116 -7 -56 -77 7 -57 C 37 -51 46 -35 51 2 23 -19 31 3 5 -9 C 0 18 -36 28 -11 64 -35 54 -29 67 -66 50");
        P("426299","-84 8 C -84 -46 -15 -82 30 -37 C 1 -49 -50 -39 -84 8");
        P("141c37","-64 12 C -32 19 -14 -3 5 -28 C -2 13 -19 25 -61 41");
        Dot("e69371",-12,23,8,11);Dot("ffeea5",-13,35,3);
        if(t>11.31 || Sin(t*3)>.988f)P("172343","16 16 C 19 10 25 9 31 15",2.7f);
        else {Dot("16213b",26,14,4,7);Dot("fffada",27,11,1.6f);Ray("14203d",2.6f,18,9,31,8);}
        if(t>11.09){P("913c36","24 29 39 34 C 35 45 28 42 24 29");Dot("60ea675a",16,26,10,5);}
        else Ray("672d3a",1.8f,33,35,39,33);
        Ray("db7d64",1.2f,11,25,23,23);
        P("ff5d3a","-68 53 C -39 57 0 85 19 61 23 91 -56 108 -81 80");
        var f=At(-59,78,1,4*breeze);
        P("e8343c","9 -8 C -87 44 -142 -28 -258 39 -211 33 -222 54 C -130 11 -110 94 10 19");
        P("ff9c4d","4 -10 C -90 39 -150 -30 -258 39 C -147 -14 -80 61 8 -4");
        g.Restore(f);
        float ex=56+extension*21,ey=177-56*lift-80*extension;
        float hx=135+42*extension,hy=170-167*lift-102*extension;
        Ray("101b38",49,-22,123,ex,ey);Ray("314b81",37,-22,119,ex,ey-4);
        Ray("ffbf8e",16,hx-26,hy+22,hx+2,hy+4);
        Dot("ffd39c",hx,hy+1,11,8);
        Ray("ffce9b",6,hx+1,hy+5,hx+20,hy-10);Ray("f4b783",6,hx-2,hy,hx+6,hy-13);
        Ray("ffbd83",6,hx-3,hy+8,hx+17,hy+2);
        Ray("192749",45,ex,ey,hx-36,hy+30);Ray("41659a",27,ex-4,ey-6,hx-41,hy+24);
        Ray("ffa15a",7,hx-49,hy+13,hx-25,hy+41);
        g.Restore(a);
    }

    static void Rails(float time){
        for(int lane=0;lane<2;lane++){
            float y=562+lane*120;
            Rect("111e42",-120,y,1600,65);
            Rect("284676",-120,y,1600,10);
            Ray("f6b492",3,-100,y,1400,y);
            for(int i=0;i<38;i++){
                float x=i*48-(float)(time*750%48)-40;
                Ray("080f23",9,x,y+14,x-33,y+59);
            }
        }
    }
    static void Cable(float x,float y){
        var a=At(x,y);
        P("101934","-1700 0 C -1220 135 -820 134 -400 6 C 145 94 340 111 760 11 C 1120 65 1600 88 1790 14",3);
        P("141c3a","-1690 16 C -1210 176 -820 167 -400 21 C 145 126 340 144 760 26 C 1120 91 1600 121 1790 29",2);
        for(int i=-1560;i<1800;i+=1160)Signal(i);
        g.Restore(a);
    }
    static void SparkTrail(float x,float y,float u){
        for(int i=0;i<35;i++){
            float age=(float)((u*.72+i*.073)%1);
            float px=x-age*(500+80*Sin(i)),py=y+age*(65*Sin(i*5)+63*Sin(u*4-age*3));
            if(i%5==0)Star(px,py,(1-age)*6,"fff2cc");
            else Dot("ffc476",px,py,(1-age)*2+.2f);
        }
    }
    static void Platform(float u){
        Sky(10*u);
        Cable(-622-u*9,-36);
        Rails(0);
        // Station balustrade.
        for(int i=0;i<15;i++){
            float pole=-80+i*121-u*14;
            Rect("0a1633",pole,497,8,230);
        }
        Rect("0a1633",-50,505,1480,12);
        Rect("3682ad",-50,505,1480,2);
        Rect("0a1633",-50,578,1480,6);
        Rect("101735",-50,674,1480,68);
        Rect("f1bc79",-50,672,1480,5);
        var shot=At(394-u*4,382-u*2,1.62f+.02f*u);
        float lift=S((u-.25)/1.5),ext=S((u-2.1)/.48);
        float toss=S((u-2.55)/1.6);
        Girl(0,0,1,lift,ext*.98f-.42f*S((u-2.58)/1.13));
        float x=135+42*ext+429*toss,y=170-167*lift-102*ext-28-24*Sin(4*toss);
        if(toss>0.01)SparkTrail(x,y,u);
        Plane(x,y,.67f-.19f*toss,-12-5*Sin(u*2)+22*Sin(5*toss));
        if(u<2.59f){
            Dot("ffce94",x+1,y+31,10,6);Ray("e89168",7,x+14,y+30,x+14,y+21);
            Ray("ffbf8e",6,x+9,y+32,x+9,y+20);
            Ray("ffd39c",9,x-6,y+30,x+2,y+15);
        }
        g.Restore(shot);
        var canopy=At(-u*10,0);
        P("0a142e","-5 -10 486 -10 -5 177");
        Ray("233c68",7,-17,183,475,-4);
        Ray("0c162d",17,85,0,85,745);Ray("1d355e",4,96,137,96,736);
        Ray("0b152e",9,85,267,289,63);
        Ray("ffe4ae",6,157,101,321,41);
        Glow("90ffe09e",193,88,99);
        Rect("101e3f",128,129,66,69);Rect("fdd99c",140,142,41,5);
        Star(160,172,12,"f8d395");
        g.Restore(canopy);
    }
    static void Crossing(float u){
        Sky(u*480);
        float x=50+542*S(u/1.15)+92*u;
        float y=276-61*Sin(u*2.13)+25*Sin(u*1.7);
        Rails(u);
        for(int i=-1;i<6;i++){
            float px=i*590-u*465;
            Rect("213053",px,423,8,155);
            Ray("1b264d",10,px,425,px-66,424);
            Glow("75ffe19b",px-65,432,61);
            Ray("ffe09d",6,px-70,428,px-48,428);
        }
        float shift=(float)(u*185%1160);
        Cable(-310-shift,-58);
        SparkTrail(x,y,u);
        Plane(x,y,1.21f+.14f*Sin(3*u),-4-18*Cos(u*2.13));
        // An approaching headlight and a final, fast foreground wipe.
        float eng=1580-1230*S((u-2.6)/1.42);
        var head=At(eng,485);
        P("fdd29b","-9 13 C -9 -55 21 -124 104 -124 1180 -124 1180 105 -20 105");
        P("0e2442","-4 -5 C -1 -66 35 -108 93 -108 172 -108 172 3");
        P("d44332","-17 53 1192 44 1192 61 -19 70");
        for(int i=0;i<10;i++){Rect("ffa950",210+i*124,-101,99,95);Rect("ffe2a7",216+i*124,-97,89,82);}
        Glow("ffffcc80",10,26,194);
        Ray("fffde6",16,7,27,42,27);
        if(u>1.93f){
            float reach=S((u-1.93f)/.97f);
            var beam=At(8,26);
            g.ScaleTransform(1+reach*.40f,.08f+reach);
            using(var brush=new LinearGradientBrush(new Point(-1100,0),new Point(11,0),C("00fff8cb"),C("bdffecc4")))
                g.FillPolygon(brush,new PointF[]{new Point(6,-6),new Point(-1100,-139),new Point(-1100,200),new Point(6,12)});
            g.Restore(beam);
        }
        g.Restore(head);
        for(int i=0;i<4;i++)Rect("081329",1680-u*1240+i*1560,-10,85,765);
    }
    static void Window(float x,float u,bool main){
        var a=At(x,0);
        Rect("152947",-15,113,606,432);Rect("e68b50",-8,122,592,412);
        var glass=g.Save();
        g.SetClip(new RectangleF(0,130,578,394),CombineMode.Intersect);
        Grad(118,430,"ffaf63","fff0b0");
        for(int i=0;i<3;i++){
            float xx=i*250+110;
            Ray("b46049",7,xx,72,xx,184);Ray("b46049",6,xx,181,xx-23,217);
            Ray("b46049",6,xx,181,xx+23,217);Ray("b46049",6,xx-23,217,xx+23,217);
        }
        Ray("fffac6",10,14,148,521,148);
        Rect("c86241",0,445,590,127);
        if(main){
            float up=S((u-1.63)/1.21);
            var guest=At(424,358,1,5*Sin(u*2));
            P("613653","-72 190 C -74 111 -67 56 -21 42 -23 21 -50 18 -58 1 -46 -21 C -38 -101 68 -73 57 -13 30 48 C 78 70 114 93 112 222");
            P("392d52","-62 -26 C -68 -100 63 -106 68 -37 54 31 17 38 C 25 9 9 -25 -8 -12 -16 7 -28 -21");
            P("f88e41","-47 56 19 76 63 45 73 69 16 106 -53 83");
            g.Restore(guest);
            float hx=273-up*43,hy=480-146*up;
            Ray("3a3157",45,398,460,319,482);
            Ray("3a3157",44,319,481,hx+30,hy+28);
            Ray("74395a",16,hx+24,hy+22,hx,hy);
            Ray("74395a",6,hx+7,hy+4,hx-19,hy-10);Ray("74395a",6,hx,hy+5,hx-17,hy+4);
            var twin=At(hx,hy-35,1,9);
            g.ScaleTransform(-1,1);Plane(0,0,.90f,1);
            g.Restore(twin);
            Ray("753957",10,hx+5,hy,hx-5,hy-16);if(up>.86f)Star(hx-110,hy-51,8+5*Sin(9*u),"fffef3");
        }
        P("26fffef9","96 130 162 130 29 524 -37 524");
        P("23fffef9","459 130 511 130 378 524 326 524");
        g.Restore(glass);
        Rect("18365b",0,221,580,6);
        g.Restore(a);
    }
    static void Arrival(float u){
        float shift=1943*(1-S(.12+u/1.99));
        Grad(-5,730,"193a64","657faa");
        Rect("14213f",0,43,1280,15);Rect("edb66e",0,87,1280,7);
        Rect("ee5037",0,568,1280,36);Rect("ffbb5f",0,600,1280,7);
        Rect("13203d",0,667,1280,61);
        for(int j=-4;j<2;j++){
            float x=616+j*759+shift;
            if(x>1285||x< -757)continue;
            Window(x,u,j==0);
            Rect("23365b",x-95,62,10,579);Rect("0b1c38",x-83,62,6,579);
        }
        Glow("7effb74c",876,329,411);
        float girlX=286+30*S(u/3.7);
        Girl(girlX,390,1.95f,S((u-2.37)/.94),.18f*S((u-3.1)/.82));
        for(int j=0;j<19;j++){
            float q=S((u-2.24-j*.02)/1.05);
            if(q>.02)Star(575+19*j+7*Sin(j),392+85*Sin(j*1.51)-q*119,q*(4+3*Sin(j+u*4)),"fff1cc");
        }
    }
    static void Paint(Bitmap bmp,int frame){
        t=frame/24.0;
        using(g=Graphics.FromImage(bmp)){
            g.SmoothingMode=SmoothingMode.AntiAlias;
            float u=frame%96/24f;
            if(frame<96)Platform(u);
            else if(frame<192)Crossing(u);
            else Arrival(u);
            // Airborne lights drift continuously over the cuts.
            for(int j=0;j<38;j++){
                float x=(float)((j*783.1-38*t+1000)%1450)-78;
                float y=70+((j*941)%590)+22*Sin(j*.77+t*2);
                float k=1.8f+1.5f*Sin(j+t*4);
                if(j%8==0)Glow("74ffca91",x,y,k*9);
                Dot(j%2==0?"beffdda4":"83c2f2ff",x,y,k*.56f);
            }
        }
    }
    static void Music(string target){
        int rate=48000,count=rate*12;
        using(var w=new BinaryWriter(File.Create(target))){
            Action<string> id=(str)=>w.Write(System.Text.Encoding.ASCII.GetBytes(str));
            id("RIFF");w.Write(36+count*2);id("WAVE");id("fmt ");w.Write(16);w.Write((short)1);w.Write((short)1);
            w.Write(rate);w.Write(rate*2);w.Write((short)2);w.Write((short)16);id("data");w.Write(count*2);
            double[] notes={64,71,76,78,71,68,66,71,76,81,83,88,83,78,76,71,73,68,71,76,78,83,88,95};
            int[] bass={40,37,33,35,37,40};
            for(int i=0;i<count;i++){
                double x=i/(double)rate, m=0;
                for(int j=Math.Max(0,(int)(x*2)-6);j<=x*2;j++){
                    double a=x-j*.5,f=2*Math.PI*440*Math.Pow(2,(notes[j]-69)/12)*a;
                    m+=.147*S(a/.012)*Math.Exp(-2.35*a)*(Math.Sin(f)+.23*Math.Sin(f*2.004)+.13*Math.Sin(f*3.03));
                }
                double z=x%2,baseTone=z*440*Math.Pow(2,(bass[(int)(x/2)]-69)/12.0)*Math.PI*2;
                m+=.124*S(z/.24)*S((2-z)/.53)*(Math.Sin(baseTone)+.4*Math.Sin(baseTone*1.5));
                m+=.07*Math.Exp(-Math.Pow(x-8,2)*1.16)*Math.Sin(380*x+11*Math.Sin(22*x));
                w.Write((short)(m*32000*S((12-x)/1.08)));
            }
        }
    }
    public static void Main(string[] args){
        CultureInfo.CurrentCulture=CultureInfo.InvariantCulture;
        string dest="site/demo/";
        Directory.CreateDirectory(dest);
        using(var b=new Bitmap(W,H,PixelFormat.Format24bppRgb)){
            Paint(b,58);
            b.Save(dest+"poster.jpg",ImageFormat.Jpeg);
            if(args.Length==0){Console.WriteLine("Poster rendered. Supply ffmpeg path to export MP4.");return;}
            string wav=dest+"score-"+Guid.NewGuid().ToString("N")+".wav";
            Music(wav);
            var psi=new ProcessStartInfo(args[0],"-v error -y -f rawvideo -pix_fmt bgr24 -s 1280x720 -r 24 -i pipe:0 -i "+wav+
                " -c:a aac -b:a 112k -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -movflags +faststart "+dest+"demo.mp4");
            psi.UseShellExecute=false;psi.RedirectStandardInput=true;
            using(var proc=Process.Start(psi)){
                byte[] raw=new byte[W*H*3];
                using(var stream=proc.StandardInput.BaseStream){
                    for(int i=0;i<288;i++){
                        Paint(b,i);
                        var read=b.LockBits(new Rectangle(0,0,W,H),ImageLockMode.ReadOnly,b.PixelFormat);
                        Marshal.Copy(read.Scan0,raw,0,raw.Length);
                        b.UnlockBits(read);
                        stream.Write(raw,0,raw.Length);
                    }
                }
                proc.WaitForExit();
                if(proc.ExitCode!=0)throw new Exception("Encoding failed");
            }
            File.Delete(wav);
        }
    }
}
