import weka.core.*; import weka.core.converters.ConverterUtils.DataSource;
import weka.classifiers.*; import weka.clusterers.*; import weka.associations.*; import weka.attributeSelection.*;
import java.nio.file.*; import java.util.*; import java.util.concurrent.*;
/** 用法: Run <inputs> <outputs> <stage1|stage2>；設定與 GUI 相同，結果寫成文字檔。 */
public class Run {
  static Path in, out;
  static final String RF="weka.classifiers.trees.RandomForest -P 100 -I %d -num-slots 1 -K 0 -M 1.0 -V 0.001 -S 1";
  static Instances load(String f, boolean cls) throws Exception { Instances d=new DataSource(in.resolve(f).toString()).getDataSet(); if(cls)d.setClassIndex(d.numAttributes()-1); return d; }
  static Classifier make(String spec) throws Exception { String[] o=Utils.splitOptions(spec); String n=o[0]; o[0]=""; return AbstractClassifier.forName(n,o); }
  static String bal(String filter,String spec){ int i=spec.indexOf(' '); String c=i<0?spec:spec.substring(0,i), r=i<0?"":" --"+spec.substring(i);
    return "weka.classifiers.meta.FilteredClassifier -F \""+filter.replace("\\","\\\\").replace("\"","\\\"")+"\" -S 1 -W "+c+r; }
  static Callable<String> cls(String name,String tr,String te,String spec){ return ()->{
    Instances a=load(tr,true), b=load(te,true); Classifier c=make(spec); c.buildClassifier(a);
    Evaluation e=new Evaluation(a); e.evaluateModel(c,b); double[][] m=e.confusionMatrix();
    String s="Scheme: "+spec+"\nTrain: "+tr+" ("+a.numInstances()+")  Test: "+te+" ("+b.numInstances()+")  Weka "+Version.VERSION+"\n\n"+(spec.contains("RandomForest")?"":c.toString())+"\n"+e.toSummaryString("=== Summary ===\n",false)+"\n"+e.toClassDetailsString()+"\n"+e.toMatrixString();
    Files.writeString(out.resolve("cls_"+name+".txt"),s);
    return String.format("CLS,%s,%d,%.4f,%.3f,%.3f,%.3f,%.3f,%.3f,%.0f,%.0f,%.0f,%.0f",name,b.numInstances(),e.pctCorrect(),e.precision(1),e.recall(1),e.fMeasure(1),e.areaUnderROC(1),e.areaUnderPRC(1),m[1][1],m[0][1],m[1][0],m[0][0]); }; }
  static Callable<String> km(String tag,String f,int k,int seed,boolean raw){ return ()->{
    Instances d=load(f,false); SimpleKMeans c=new SimpleKMeans();
    c.setOptions(Utils.splitOptions("-init 1 -N "+k+" -A \"weka.core.EuclideanDistance "+(raw?"-D ":"")+"-R first-last\" -I 500 -O -num-slots 1 -S "+seed)); c.buildClusterer(d);
    String base="km_"+tag+"_k"+k+"_s"+seed; if(seed==1||k==3) Files.writeString(out.resolve(base+".txt"),c.toString());
    return "KM,"+tag+","+k+","+seed+","+c.getSquaredError()+","+Arrays.toString(c.getAssignments()).replaceAll("[\\[\\], ]+"," ").trim(); }; }
  static Callable<String> em(int seed){ return ()->{ Instances d=load("kmeans_m0_m9.arff",false); EM c=new EM();
    c.setOptions(Utils.splitOptions("-I 100 -N 3 -M 1.0E-6 -S "+seed)); c.buildClusterer(d); ClusterEvaluation e=new ClusterEvaluation(); e.setClusterer(c); e.evaluateClusterer(d);
    Files.writeString(out.resolve("em_k3_s"+seed+".txt"),c+"\n"+e.clusterResultsToString()); StringBuilder s=new StringBuilder(); for(double x:e.getClusterAssignments())s.append((int)x).append(' ');
    return "EM,m0_m9,3,"+seed+","+e.getLogLikelihood()+","+s.toString().trim(); }; }
  static Callable<String> rank(String name,String f,boolean cfs){ return ()->{ Instances d=load(f,true); AttributeSelection s=new AttributeSelection();
    if(cfs){s.setEvaluator(new CfsSubsetEval()); s.setSearch(new BestFirst());} else {s.setEvaluator(new InfoGainAttributeEval()); s.setSearch(new Ranker());}
    s.SelectAttributes(d); Files.writeString(out.resolve("attr_"+name+".txt"),s.toResultsString()); return "ATTR,"+name; }; }
  static Callable<String> ap(String t,String sup){ return ()->{ Instances d=load("apriori_"+t+".arff",true); Apriori a=new Apriori();
    a.setOptions(Utils.splitOptions("-N 10000 -T 0 -C 0.05 -D 0.01 -U 1.0 -M "+sup+" -S -1.0 -A -c -1")); a.buildAssociations(d);
    String s=a.toString(); Files.writeString(out.resolve("apriori_"+t+"_"+sup+".txt"),s); return "AP,"+t+","+sup+","+s.lines().filter(x->x.contains("==>")).count(); }; }
  public static void main(String[] v) throws Exception { in=Path.of(v[0]); out=Path.of(v[1]); List<Callable<String>> t=new ArrayList<>();
    if(v[2].equals("stage1")){
      String J="weka.classifiers.trees.J48 -C 0.25 -M 2", NB="weka.classifiers.bayes.NaiveBayes", IB="weka.classifiers.lazy.IBk -K 1 -W 0 -A \"weka.core.neighboursearch.LinearNNSearch -A \\\"weka.core.EuclideanDistance -R first-last\\\"\"", CB="weka.filters.supervised.instance.ClassBalancer -num-intervals 10", R1=String.format(RF,100), R5=String.format(RF,500);
      for(String te:new String[]{"430","388"}){ String p="team"+te+"_", b="team_test"+te+".arff", a="team_train.arff";
        t.add(cls(p+"J48",a,b,J)); t.add(cls(p+"RF",a,b,R1)); t.add(cls(p+"NB",a,b,NB)); t.add(cls(p+"IBk",a,b,IB));
        t.add(cls(p+"RF_ClassBalancer",a,b,bal(CB,R1))); t.add(cls(p+"RF_SpreadSubsample",a,b,bal("weka.filters.supervised.instance.SpreadSubsample -M 1.0 -X 0.0 -S 1",R1)));
        t.add(cls(p+"RF_CfsSubset",a,b,bal("weka.filters.supervised.attribute.AttributeSelection -E \"weka.attributeSelection.CfsSubsetEval -P 1 -E 1\" -S \"weka.attributeSelection.BestFirst -D 1 -N 5\"",R1))); }
      for(String m:new String[]{"month1","month3"}) for(boolean w:new boolean[]{false,true}) { String s=w?"_balanced":"";
        t.add(cls(m+"_J48"+s,m+"_train.arff",m+"_test.arff",w?bal(CB,J):J)); t.add(cls(m+"_RF"+s,m+"_train.arff",m+"_test.arff",w?bal(CB,R5):R5));
        t.add(cls(m+"_NB"+s,m+"_nb_train.arff",m+"_nb_test.arff",w?bal(CB,NB):NB)); }
      for(int k=2;k<=8;k++)for(int s=1;s<=10;s++)t.add(km("m0_m9","kmeans_m0_m9.arff",k,s,true));
      for(int s=1;s<=10;s++){t.add(km("m0_m12","kmeans_m0_m12.arff",3,s,true));t.add(km("norm","kmeans_m0_m9.arff",3,s,false));t.add(em(s));}
      t.add(rank("team_infogain","team_train.arff",false)); t.add(rank("team_cfs","team_train.arff",true)); t.add(rank("month1_infogain","month1_train.arff",false)); t.add(rank("month3_infogain","month3_train.arff",false));
    } else for(String h:new String[]{"zero","missing"}) for(String s:new String[]{"0.02","0.05"}) t.add(ap(h,s));
    ExecutorService x=Executors.newFixedThreadPool(8); List<String> r=new ArrayList<>(); for(Future<String> f:x.invokeAll(t)) try{r.add(f.get());}catch(ExecutionException e){r.add("ERROR "+e.getCause());e.getCause().printStackTrace();} x.shutdown();
    Files.write(out.resolve(v[2]+"_results.txt"),r); for(String l:r) if(!l.startsWith("KM")&&!l.startsWith("EM")) System.out.println(l); }
}
