package es.entrenamodelosml;

import java.text.Normalizer;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

import org.json.JSONArray;
import org.json.JSONException;
import org.json.JSONObject;

/**
 * Clasificador de texto lineal (Naive Bayes o regresión logística) en Java puro.
 * Misma especificación que clasificador_texto.js y clasificador_texto.h.
 */
public class ClasificadorLineal {
  private static final String ORIGEN = "áàäâéèëêíìïîóòöôúùüûñç";
  private static final String DESTINO = "aaaaeeeeiiiioooouuuunc";

  public final String[] clases;
  private final Map<String, Integer> indice = new HashMap<String, Integer>();
  private final double[][] pesos;
  private final double[] sesgos;
  private final double[] idf;
  private final boolean normaL2;

  public ClasificadorLineal(String json) throws JSONException {
    JSONObject m = new JSONObject(json);
    JSONArray c = m.getJSONArray("clases");
    clases = new String[c.length()];
    for (int i = 0; i < clases.length; i++) clases[i] = c.getString(i);
    JSONArray v = m.getJSONArray("vocabulario");
    for (int i = 0; i < v.length(); i++) indice.put(v.getString(i), i);
    JSONArray p = m.getJSONArray("pesos");
    pesos = new double[p.length()][];
    for (int k = 0; k < pesos.length; k++) pesos[k] = aVector(p.getJSONArray(k));
    sesgos = aVector(m.getJSONArray("sesgos"));
    idf = m.isNull("idf") ? null : aVector(m.getJSONArray("idf"));
    normaL2 = m.getBoolean("norma_l2");
  }

  private static double[] aVector(JSONArray a) throws JSONException {
    double[] r = new double[a.length()];
    for (int i = 0; i < r.length; i++) r[i] = a.getDouble(i);
    return r;
  }

  public static List<String> tokenizar(String texto) {
    List<String> tokens = new ArrayList<String>();
    StringBuilder actual = new StringBuilder();
    String t = Normalizer.normalize(texto, Normalizer.Form.NFC);
    for (int i = 0; i < t.length(); ) {
      int cp = t.codePointAt(i);
      i += Character.charCount(cp);
      String ch = new String(Character.toChars(cp)).toLowerCase();
      int pos = ch.length() == 1 ? ORIGEN.indexOf(ch.charAt(0)) : -1;
      char c = pos >= 0 ? DESTINO.charAt(pos) : (ch.length() == 1 ? ch.charAt(0) : 0);
      if ((c >= 'a' && c <= 'z') || (c >= '0' && c <= '9')) {
        actual.append(c);
      } else if (actual.length() > 0) {
        tokens.add(actual.toString());
        actual.setLength(0);
      }
    }
    if (actual.length() > 0) tokens.add(actual.toString());
    return tokens;
  }

  /** Devuelve las probabilidades de cada clase, en el orden de {@link #clases}. */
  public double[] clasificar(String frase) {
    Map<Integer, Double> valor = new HashMap<Integer, Double>();
    for (String tk : tokenizar(frase)) {
      Integer i = indice.get(tk);
      if (i != null) valor.put(i, (valor.containsKey(i) ? valor.get(i) : 0.0) + 1.0);
    }
    if (idf != null) for (Map.Entry<Integer, Double> e : valor.entrySet()) e.setValue(e.getValue() * idf[e.getKey()]);
    if (normaL2 && !valor.isEmpty()) {
      double s = 0;
      for (double x : valor.values()) s += x * x;
      s = Math.sqrt(s);
      for (Map.Entry<Integer, Double> e : valor.entrySet()) e.setValue(e.getValue() / s);
    }
    double[] p = new double[sesgos.length];
    double max = Double.NEGATIVE_INFINITY;
    for (int c = 0; c < p.length; c++) {
      double acc = sesgos[c];
      for (Map.Entry<Integer, Double> e : valor.entrySet()) acc += e.getValue() * pesos[c][e.getKey()];
      p[c] = acc;
      max = Math.max(max, acc);
    }
    double suma = 0;
    for (int c = 0; c < p.length; c++) { p[c] = Math.exp(p[c] - max); suma += p[c]; }
    for (int c = 0; c < p.length; c++) p[c] /= suma;
    return p;
  }
}
