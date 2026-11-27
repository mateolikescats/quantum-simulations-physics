import com.comsol.model.*;
import com.comsol.model.util.*;
import java.io.*;

/*
 * Barrido R_int_var para r = n1 = 4 (barrera central superelíptica).
 * 1) Exporta r=3, xi=10 nm a partir de la solución ya guardada en la recuperación.
 * 2) Para r=4 y xi = 2.5, 5, 7.5, 10 nm (x_imp1 = xi/2) barre a = 0.1:0.1:AMAX nm
 *    y exporta schr.Ei + v_nn (misma expresión que gev21).
 */
public class RunR4 {
  static final String OUT = "/home/mateo/Documents/Comsol_proyecto/Proyecto2026-2/Anillos cuánticos 2D/R_int_var/data/";
  static final String REC = "/home/mateo/comsol_r4_work/recovery_copy.mph";
  static final String AMAX = "8.1";

  static void log(String s) {
    System.out.println("[RunR4] " + s);
  }

  static void export(Model model, String data, String file) {
    String g = "gevR4x", t = "tblR4x", e = "expR4x";
    try { model.result().numerical().remove(g); } catch (Exception ex) { }
    try { model.result().table().remove(t); } catch (Exception ex) { }
    try { model.result().export().remove(e); } catch (Exception ex) { }
    model.result().table().create(t, "Table");
    NumericalFeature ev = model.result().numerical().create(g, "EvalGlobal");
    ev.set("data", data);
    ev.set("expr", new String[]{"schr.Ei", "schr.Ei + v_nn", "a1_in", "x_imp1", "n1"});
    ev.set("unit", new String[]{"eV", "eV", "nm", "nm", "1"});
    ev.set("descr", new String[]{"Valor propio", "Energia", "Radio anillo interno", "x_imp1", "n1"});
    try { ev.set("outersolnum", "all"); } catch (Exception ex) { log("outersolnum: " + ex.getMessage()); }
    ev.set("table", t);
    ev.setResult();
    ExportFeature ex = model.result().export().create(e, "Table");
    ex.set("table", t);
    ex.set("filename", OUT + file);
    ex.run();
    log("exportado " + file);
  }

  public static void main(String[] args) throws IOException { run(); }

  public static Model run() throws IOException {
    log("cargando recuperación");
    Model model = ModelUtil.loadRecovery("Model", REC);
    String data = model.result().numerical("gev21").getString("data");
    log("dataset gev21 = " + data + ", n1=" + model.param().get("n1") + ", x_imp1=" + model.param().get("x_imp1"));

    // 1) r=3, xi=10 (solución ya presente)
    model.param().set("n1", "3");
    model.param().set("x_imp1", "5 [nm]");
    export(model, data, "r3_xi10.txt");

    // 2) r=4
    String[] xis = {"2.5", "5", "7.5", "10"};
    String[] ximp = {"1.25", "2.5", "3.75", "5"};
    model.param().set("n1", "4");
    StudyFeature ps = model.study("std1").feature("param");
    ps.set("pname", new String[]{"a"});
    ps.set("plistarr", new String[]{"range(0.1,0.1," + AMAX + ")"});
    ps.set("punit", new String[]{""});
    for (int k = 0; k < xis.length; k++) {
      String f = "r4_xi" + xis[k] + ".txt";
      model.param().set("x_imp1", ximp[k] + " [nm]");
      log("resolviendo r=4, xi=" + xis[k] + " nm");
      long t0 = System.currentTimeMillis();
      model.study("std1").run();
      log("listo en " + (System.currentTimeMillis() - t0) / 1000 + " s");
      export(model, data, f);
    }
    log("FIN");
    return model;
  }
}
