import java.awt.*;
import java.lang.instrument.*;
import java.lang.reflect.*;
import java.util.*;
import javax.swing.*;
public class GuiProbe {
 static Instrumentation inst;
 static JFrame frame;
 static Class<?> cls(String name) throws Exception{
 for(Class<?> c:inst.getAllLoadedClasses())if(c.getName().equals(name))return c;
 throw new Exception(name);}
 static Object get(Object obj,String method,Object... args)throws Exception{
 outer:for(Method m:obj.getClass().getMethods()) if(m.getName().equals(method)&&m.getParameterCount()==args.length){
 for(int i=0;i<args.length;i++)if(!m.getParameterTypes()[i].isInstance(args[i]))continue outer;
 m.setAccessible(true);return m.invoke(obj,args);}
 throw new Exception(obj.getClass()+"."+method);}
 static void click(String label)throws Exception{
 SwingUtilities.invokeAndWait(()->{
 for(Component a:frame.getJMenuBar().getComponents())if(a instanceof JMenu&&"Reasoner".equals(((JMenu)a).getText())){
 JMenu menu=(JMenu)a;menu.doClick();
 for(Component b:menu.getMenuComponents())if(b instanceof JMenuItem){
 JMenuItem mi=(JMenuItem)b; log("menu="+mi.getText()+" enabled="+mi.isEnabled());
 if(mi.getText().equalsIgnoreCase(label)){MenuSelectionManager.defaultManager().clearSelectedPath();mi.doClick();return;}
 }throw new RuntimeException("Missing "+label);}
 throw new RuntimeException("No Reasoner menu");});}
 static void log(String s){System.out.println("GUI-PROBE "+s);}
 public static void premain(String arg,Instrumentation i){inst=i;new Thread(()->{
 try{
 Thread.sleep(11500);
 log("java="+System.getProperty("java.runtime.version"));
 for(int count=0;count<90&&frame==null;count++){Thread.sleep(500);for(Frame f:Frame.getFrames())if(f instanceof JFrame&&f.isVisible()){log(f+" "+f.getTitle());if(((JFrame)f).getJMenuBar()!=null)frame=(JFrame)f;}}
 if(frame==null)throw new Exception("No visible workspace");
 Object pm=cls("org.protege.editor.core.ProtegeManager").getMethod("getInstance").invoke(null);
 Object kit=((java.util.List)get(get(pm,"getEditorKitManager"),"getEditorKits")).get(0);
 Object model=get(kit,"getModelManager"),rm=get(model,"getOWLReasonerManager"),df=get(model,"getOWLDataFactory");
 log("ontology="+get(get(model,"getActiveOntology"),"getOntologyID"));
 click("Pellet");Thread.sleep(900);click("Start reasoner");
 for(int k=0;k<180;k++){Thread.sleep(1000);
 if(k%10==0)log("status="+get(rm,"getReasonerStatus"));
 if((boolean)get(rm,"isClassified"))break;}
 log("final="+get(rm,"getReasonerStatus"));
 if(!(boolean)get(rm,"isClassified"))throw new Exception("Classification failed");
 Object r=get(rm,"getCurrentReasoner");
 log("engine="+get(r,"getReasonerName")+" class="+r.getClass()+" consistent="+get(r,"isConsistent"));
 log("unsatisfiable="+get(get(r,"getUnsatisfiableClasses"),"getEntitiesMinusBottom"));
 log("rules="+((Set)get(get(r,"getKB"),"getRules")).size());
 Method iri=cls("org.semanticweb.owlapi.model.IRI").getMethod("create",String.class);
 Object ws=get(kit,"getWorkspace");
 SwingUtilities.invokeAndWait(()->{try{
 frame.setBounds(15,15,1450,910);
 ws.getClass().getMethod("setSelectedTab",int.class).invoke(ws,2);
 }catch(Exception e){throw new RuntimeException(e);}});
 Thread.sleep(1700);
 String z="https://example.org/ahaf/zakat#";
 Object prop=get(df,"getOWLObjectProperty",iri.invoke(null,z+"applicableRate"));
 for(String key:new String[]{"RAINFED","COSTIRRIGATION","UNKNOWN"}){
 String id="CASE_AGR_"+key+"_001";
 Object ind=get(df,"getOWLNamedIndividual",iri.invoke(null,z+id));
 if(!(boolean)get(get(model,"getActiveOntology"),"containsIndividualInSignature",get(ind,"getIRI")))continue;
 SwingUtilities.invokeAndWait(()->{try{
 get(get(ws,"getOWLSelectionModel"),"setSelectedEntity",ind);
 }catch(Exception e){throw new RuntimeException(e);}});
 Thread.sleep(1700);
 javax.imageio.ImageIO.write(new Robot().createScreenCapture(frame.getBounds()),"png",new java.io.File(System.getProperty("user.home"),id+".png"));
 log(id+"="+get(get(r,"getObjectPropertyValues",ind,prop),"getFlattened"));
 }
 log("DONE");
 }catch(Throwable e){e.printStackTrace();log("FAILED");}
 }).start();}
}
