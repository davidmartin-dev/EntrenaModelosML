package es.entrenamodelosml;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashMap;
import java.util.Iterator;
import java.util.List;
import java.util.Map;

import org.json.JSONArray;
import org.json.JSONException;
import org.json.JSONObject;

/**
 * Motor de EntrenaModelosML para usar un modelo exportado (formato «portable», versión 1)
 * en Java puro: sirve para Android (App Inventor) y para cualquier JVM.
 * Hace las mismas cuentas que motor.py (el motor de referencia) y motor.js.
 *
 * Licencia MIT. https://github.com/davidmartin-dev/EntrenaModelosML
 */
public class Motor {
  public static final int VERSION_FORMATO = 1;
  public static final int FS = 16000;

  /** Imagen en píxeles ARGB (como Bitmap.getPixels de Android). */
  public static class Imagen {
    public final int[] argb;
    public final int ancho;
    public final int alto;

    public Imagen(int[] argb, int ancho, int alto) {
      this.argb = argb;
      this.ancho = ancho;
      this.alto = alto;
    }
  }

  // --- Tablas -----------------------------------------------------------------------------

  static final class Tabla {
    float[] f;
    int[] i;
    int[] forma;
  }

  private static final String B64 = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";

  static byte[] base64(String s) {
    int[] valor = new int[128];
    Arrays.fill(valor, -1);
    for (int k = 0; k < 64; k++) valor[B64.charAt(k)] = k;
    int n = s.length();
    while (n > 0 && s.charAt(n - 1) == '=') n--;
    byte[] salida = new byte[n * 3 / 4];
    int acc = 0, bits = 0, j = 0;
    for (int k = 0; k < n; k++) {
      int v = valor[s.charAt(k)];
      if (v < 0) continue;
      acc = (acc << 6) | v;
      bits += 6;
      if (bits >= 8) {
        bits -= 8;
        if (j < salida.length) salida[j++] = (byte) ((acc >> bits) & 0xff);
      }
    }
    return salida;
  }

  static float media(int h) {
    int s = (h & 0x8000) != 0 ? -1 : 1, e = (h >> 10) & 0x1f, f = h & 0x3ff;
    if (e == 0) return (float) (s * Math.pow(2, -14) * (f / 1024.0));
    if (e == 31) return f != 0 ? Float.NaN : s * Float.POSITIVE_INFINITY;
    return (float) (s * Math.pow(2, e - 15) * (1 + f / 1024.0));
  }

  static Tabla tabla(JSONObject d) throws JSONException {
    if (d == null) return null;
    Tabla t = new Tabla();
    JSONArray forma = d.getJSONArray("forma");
    t.forma = new int[forma.length()];
    int n = 1;
    for (int k = 0; k < t.forma.length; k++) {
      t.forma[k] = forma.getInt(k);
      n *= t.forma[k];
    }
    byte[] b = base64(d.getString("b64"));
    String tipo = d.getString("tipo");
    if (tipo.equals("f32")) {
      t.f = new float[n];
      for (int k = 0; k < n; k++) t.f[k] = Float.intBitsToFloat(le32(b, 4 * k));
    } else if (tipo.equals("f16")) {
      t.f = new float[n];
      for (int k = 0; k < n; k++) t.f[k] = media((b[2 * k] & 0xff) | ((b[2 * k + 1] & 0xff) << 8));
    } else if (tipo.equals("i32")) {
      t.i = new int[n];
      for (int k = 0; k < n; k++) t.i[k] = le32(b, 4 * k);
    } else if (tipo.equals("i16")) {
      t.i = new int[n];
      for (int k = 0; k < n; k++) t.i[k] = (short) ((b[2 * k] & 0xff) | ((b[2 * k + 1] & 0xff) << 8));
    } else if (tipo.equals("i8")) {
      t.i = new int[n];
      for (int k = 0; k < n; k++) t.i[k] = b[k];
    } else if (tipo.equals("u8")) {
      t.i = new int[n];
      for (int k = 0; k < n; k++) t.i[k] = b[k] & 0xff;
    } else {
      throw new JSONException("tipo de tabla desconocido: " + tipo);
    }
    return t;
  }

  private static int le32(byte[] b, int p) {
    return (b[p] & 0xff) | ((b[p + 1] & 0xff) << 8) | ((b[p + 2] & 0xff) << 16) | ((b[p + 3] & 0xff) << 24);
  }

  private static JSONObject objeto(JSONObject o, String clave) throws JSONException {
    return o.isNull(clave) ? null : o.optJSONObject(clave);
  }

  // --- Frases (2.0): subpalabras como BERT multilingüe y media de vectores ----------------

  private static boolean esControl(int cp) {
    if (cp == '\t' || cp == '\n' || cp == '\r') return false;
    int t = Character.getType(cp);
    return t == Character.CONTROL || t == Character.FORMAT || t == Character.UNASSIGNED || t == Character.PRIVATE_USE;
  }

  private static boolean esEspacio(int cp) {
    return cp == '\t' || cp == '\n' || cp == '\r' || cp == 0x0b || cp == 0x0c || Character.isSpaceChar(cp);
  }

  private static boolean esCJK(int c) {
    return (c >= 0x4E00 && c <= 0x9FFF) || (c >= 0x3400 && c <= 0x4DBF) || (c >= 0x20000 && c <= 0x2A6DF)
        || (c >= 0x2A700 && c <= 0x2B73F) || (c >= 0x2B740 && c <= 0x2B81F) || (c >= 0x2B820 && c <= 0x2CEAF)
        || (c >= 0xF900 && c <= 0xFAFF) || (c >= 0x2F800 && c <= 0x2FA1F);
  }

  private static boolean esPuntuacion(int cp) {
    if (cp >= 33 && cp <= 126 && !Character.isLetterOrDigit(cp)) return true;
    int t = Character.getType(cp);
    return t == Character.CONNECTOR_PUNCTUATION || t == Character.DASH_PUNCTUATION || t == Character.START_PUNCTUATION
        || t == Character.END_PUNCTUATION || t == Character.INITIAL_QUOTE_PUNCTUATION
        || t == Character.FINAL_QUOTE_PUNCTUATION || t == Character.OTHER_PUNCTUATION;
  }

  /** Normaliza como BertNormalizer y separa por espacios y signos (cada signo, una palabra). */
  public static List<String> palabrasBert(String texto) {
    StringBuilder limpio = new StringBuilder();
    for (int k = 0; k < texto.length(); ) {
      int cp = texto.codePointAt(k);
      k += Character.charCount(cp);
      if (cp == 0 || cp == 0xFFFD || esControl(cp)) continue;
      if (esEspacio(cp)) limpio.append(' ');
      else if (esCJK(cp)) limpio.append(' ').appendCodePoint(cp).append(' ');
      else limpio.appendCodePoint(cp);
    }
    String nfd = java.text.Normalizer.normalize(limpio, java.text.Normalizer.Form.NFD);
    StringBuilder sin = new StringBuilder();
    for (int k = 0; k < nfd.length(); ) {
      int cp = nfd.codePointAt(k);
      k += Character.charCount(cp);
      if (Character.getType(cp) != Character.NON_SPACING_MARK) sin.appendCodePoint(cp);
    }
    String t = sin.toString().toLowerCase(java.util.Locale.ROOT);
    List<String> palabras = new ArrayList<String>();
    StringBuilder actual = new StringBuilder();
    for (int k = 0; k < t.length(); ) {
      int cp = t.codePointAt(k);
      k += Character.charCount(cp);
      boolean espacio = esEspacio(cp);
      if (espacio || esPuntuacion(cp)) {
        if (actual.length() > 0) {
          palabras.add(actual.toString());
          actual.setLength(0);
        }
        if (!espacio) palabras.add(new String(Character.toChars(cp)));
      } else {
        actual.appendCodePoint(cp);
      }
    }
    if (actual.length() > 0) palabras.add(actual.toString());
    return palabras;
  }

  /** Números de las subpalabras (WordPiece: la más larga del vocabulario; «##» si sigue). */
  public static List<Integer> subpalabras(String texto, Map<String, Integer> indice, int desconocida, int maxCaracteres) {
    List<Integer> ids = new ArrayList<Integer>();
    for (String palabra : palabrasBert(texto)) {
      int[] letras = new int[palabra.codePointCount(0, palabra.length())];
      for (int k = 0, j = 0; k < palabra.length(); j++) {
        letras[j] = palabra.codePointAt(k);
        k += Character.charCount(letras[j]);
      }
      if (letras.length > maxCaracteres) {
        ids.add(desconocida);
        continue;
      }
      List<Integer> trozos = new ArrayList<Integer>();
      int inicio = 0;
      while (inicio < letras.length) {
        int fin = letras.length;
        Integer hallado = null;
        while (inicio < fin) {
          String trozo = (inicio == 0 ? "" : "##") + new String(letras, inicio, fin - inicio);
          hallado = indice.get(trozo);
          if (hallado != null) break;
          fin--;
        }
        if (hallado == null) {
          trozos.clear();
          trozos.add(desconocida);
          break;
        }
        trozos.add(hallado);
        inicio = fin;
      }
      ids.addAll(trozos);
    }
    return ids;
  }

  // --- Texto ------------------------------------------------------------------------------

  private static final String ORIGEN = "áàäâéèëêíìïîóòöôúùüûñç";
  private static final String DESTINO = "aaaaeeeeiiiioooouuuunc";

  /** Minúsculas, vocales acentuadas, ü, ñ y ç a su letra base; lo demás separa palabras. */
  public static List<String> tokenizar(String texto) {
    List<String> tokens = new ArrayList<String>();
    StringBuilder actual = new StringBuilder();
    String t = texto.toLowerCase(java.util.Locale.ROOT);
    for (int k = 0; k < t.length(); ) {
      int cp = t.codePointAt(k);
      k += Character.charCount(cp);
      char c = 0;
      if (cp < 0x10000) {
        int pos = ORIGEN.indexOf((char) cp);
        c = pos >= 0 ? DESTINO.charAt(pos) : (char) cp;
      }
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

  // --- Imagen (como ImageOps.fit de Pillow con BICUBIC) ---------------------------------------

  private static final int PRECISION = 22;

  private static double cubica(double x) {
    double a = -0.5;
    if (x < 0) x = -x;
    if (x < 1) return ((a + 2) * x - (a + 3)) * x * x + 1;
    if (x < 2) return (((x - 5) * x + 8) * x - 4) * a;
    return 0;
  }

  private static final class Coef {
    int xmin;
    int[] k;
  }

  private static Coef[] coeficientes(int tamEntrada, double ini, double fin, int tamSalida) {
    double escala = (fin - ini) / tamSalida;
    double escalaFiltro = Math.max(escala, 1);
    double soporte = 2 * escalaFiltro;
    Coef[] lista = new Coef[tamSalida];
    for (int xx = 0; xx < tamSalida; xx++) {
      double centro = ini + (xx + 0.5) * escala;
      int xmin = Math.max((int) (centro - soporte + 0.5), 0);
      int xmax = Math.min((int) (centro + soporte + 0.5), tamEntrada) - xmin;
      double[] k = new double[xmax];
      double ww = 0;
      for (int x = 0; x < xmax; x++) {
        k[x] = cubica((x + xmin - centro + 0.5) / escalaFiltro);
        ww += k[x];
      }
      Coef c = new Coef();
      c.xmin = xmin;
      c.k = new int[xmax];
      for (int x = 0; x < xmax; x++) {
        double v = ww != 0 ? k[x] / ww : 0;
        c.k[x] = (int) (v * (1 << PRECISION) + (v < 0 ? -0.5 : 0.5));
      }
      lista[xx] = c;
    }
    return lista;
  }

  private static int recortar8(long v) {
    v = v >> PRECISION;  // desplazamiento aritmético: redondea hacia abajo, como Pillow
    return v < 0 ? 0 : v > 255 ? 255 : (int) v;
  }

  /** Recorte cuadrado centrado a lado × lado (valores de 0 a 255, alto × ancho × canales). */
  public static float[] prepararImagen(Imagen img, int lado, boolean gris) {
    int ancho = img.ancho, alto = img.alto, c = gris ? 1 : 3;
    int[] pix = new int[ancho * alto * c];
    for (int k = 0; k < ancho * alto; k++) {
      int p = img.argb[k], r = (p >> 16) & 0xff, g = (p >> 8) & 0xff, b = p & 0xff;
      if (gris) {
        pix[k] = (r * 19595 + g * 38470 + b * 7471 + 0x8000) >> 16;
      } else {
        pix[3 * k] = r;
        pix[3 * k + 1] = g;
        pix[3 * k + 2] = b;
      }
    }
    double razon = (double) ancho / alto;
    double rw, rh;
    if (razon == 1) {
      rw = ancho;
      rh = alto;
    } else if (razon >= 1) {
      rw = alto;
      rh = alto;
    } else {
      rw = ancho;
      rh = ancho;
    }
    double x0 = (ancho - rw) * 0.5, y0 = (alto - rh) * 0.5;
    Coef[] ch = coeficientes(ancho, x0, x0 + rw, lado);
    Coef[] cv = coeficientes(alto, y0, y0 + rh, lado);
    int fila0 = cv[0].xmin, fila1 = cv[lado - 1].xmin + cv[lado - 1].k.length;
    boolean necesitaH = rw != ancho || x0 != 0 || lado != ancho;
    boolean necesitaV = rh != alto || y0 != 0 || lado != alto;
    int[] tmp = pix;
    int tw = ancho, desp = 0;
    if (necesitaH) {
      int filas = necesitaV ? fila1 - fila0 : alto;
      desp = necesitaV ? fila0 : 0;
      tmp = new int[filas * lado * c];
      for (int y = 0; y < filas; y++) {
        for (int xx = 0; xx < lado; xx++) {
          Coef co = ch[xx];
          for (int ci = 0; ci < c; ci++) {
            long s = 1L << (PRECISION - 1);
            for (int x = 0; x < co.k.length; x++) s += (long) pix[((y + desp) * ancho + co.xmin + x) * c + ci] * co.k[x];
            tmp[(y * lado + xx) * c + ci] = recortar8(s);
          }
        }
      }
      tw = lado;
    }
    float[] salida = new float[lado * lado * c];
    if (!necesitaV) {
      for (int k = 0; k < salida.length; k++) salida[k] = tmp[k];
      return salida;
    }
    for (int yy = 0; yy < lado; yy++) {
      Coef co = cv[yy];
      for (int x = 0; x < lado; x++) {
        for (int ci = 0; ci < c; ci++) {
          long s = 1L << (PRECISION - 1);
          for (int y = 0; y < co.k.length; y++) s += (long) tmp[((co.xmin - desp + y) * tw + x) * c + ci] * co.k[y];
          salida[(yy * lado + x) * c + ci] = recortar8(s);
        }
      }
    }
    return salida;
  }

  // --- Audio -------------------------------------------------------------------------------

  static float[] ajustarAudio(float[] x) {
    return Arrays.copyOf(x, FS);
  }

  static void fft(double[] re, double[] im) {
    int n = re.length;
    for (int i = 1, j = 0; i < n; i++) {
      int bit = n >> 1;
      for (; (j & bit) != 0; bit >>= 1) j ^= bit;
      j ^= bit;
      if (i < j) {
        double t = re[i]; re[i] = re[j]; re[j] = t;
        t = im[i]; im[i] = im[j]; im[j] = t;
      }
    }
    for (int len = 2; len <= n; len <<= 1) {
      double ang = -2 * Math.PI / len;
      for (int k = 0; k < len / 2; k++) {
        double c = Math.cos(ang * k), s = Math.sin(ang * k);
        for (int i = 0; i < n; i += len) {
          int a = i + k, b = a + len / 2;
          double tr = re[b] * c - im[b] * s, ti = re[b] * s + im[b] * c;
          re[b] = re[a] - tr;
          im[b] = im[a] - ti;
          re[a] += tr;
          im[a] += ti;
        }
      }
    }
  }

  static float[] hann(int n) {
    float[] w = new float[n];
    for (int i = 0; i < n; i++) w[i] = (float) (0.5 - 0.5 * Math.cos(2 * Math.PI * i / n));
    return w;
  }

  static float[][] bancoMel(int bandas, int nfft, double fmin, double fmax) {
    double m0 = 2595 * Math.log10(1 + fmin / 700), m1 = 2595 * Math.log10(1 + fmax / 700);
    double[] puntos = new double[bandas + 2];
    for (int i = 0; i < bandas + 2; i++) puntos[i] = 700 * (Math.pow(10, (m0 + (m1 - m0) * i / (bandas + 1)) / 2595) - 1);
    int bins = nfft / 2 + 1;
    float[][] banco = new float[bandas][bins];
    for (int b = 0; b < bandas; b++) {
      for (int k = 0; k < bins; k++) {
        double f = (double) k * FS / nfft;
        double sube = (f - puntos[b]) / (puntos[b + 1] - puntos[b]);
        double baja = (puntos[b + 2] - f) / (puntos[b + 2] - puntos[b + 1]);
        banco[b][k] = (float) Math.max(0, Math.min(sube, baja));
      }
    }
    return banco;
  }

  /** Espectrograma log-mel (tramas × bandas) de 1 s. */
  float[] logMel(float[] x) throws JSONException {
    JSONObject r = rasgos;
    int ventana = r.getInt("ventana"), salto = r.getInt("salto"), nfft = r.getInt("fft"), bandas = r.getInt("bandas");
    double eps = r.getDouble("eps");
    int tramas = 1 + (x.length - ventana) / salto;
    float[] w = hann(ventana);
    if (banco == null) banco = bancoMel(bandas, nfft, r.getDouble("fmin"), r.getDouble("fmax"));
    float[] salida = new float[tramas * bandas];
    double[] re = new double[nfft], im = new double[nfft];
    for (int t = 0; t < tramas; t++) {
      Arrays.fill(re, 0);
      Arrays.fill(im, 0);
      for (int i = 0; i < ventana; i++) re[i] = x[t * salto + i] * w[i];
      fft(re, im);
      for (int b = 0; b < bandas; b++) {
        double e = 0;
        for (int k = 0; k <= nfft / 2; k++) if (banco[b][k] != 0) e += banco[b][k] * (re[k] * re[k] + im[k] * im[k]);
        salida[t * bandas + b] = (float) Math.log(e + eps);
      }
    }
    return salida;
  }

  float[] mfcc(float[] x) throws JSONException {
    float[] lm = logMel(x);
    int B = rasgos.getInt("bandas"), N = rasgos.getInt("coeficientes"), S = rasgos.getInt("segmentos");
    int T = lm.length / B;
    double[] c = new double[T * N];
    for (int k = 0; k < N; k++) {
      double f = Math.sqrt(2.0 / B) / (k == 0 ? Math.sqrt(2) : 1);
      for (int t = 0; t < T; t++) {
        double s = 0;
        for (int n = 0; n < B; n++) s += lm[t * B + n] * (float) (Math.cos(Math.PI / B * (n + 0.5) * k) * f);
        c[t * N + k] = s;
      }
    }
    float[] salida = new float[N * (2 + S)];
    double[] todo = mediaTramos(c, N, 0, T);
    for (int k = 0; k < N; k++) {
      double d = 0;
      for (int t = 0; t < T; t++) d += (c[t * N + k] - todo[k]) * (c[t * N + k] - todo[k]);
      salida[k] = (float) todo[k];
      salida[N + k] = (float) Math.sqrt(d / T);
    }
    int base = T / S, extra = T % S, t0 = 0;
    for (int s = 0; s < S; s++) {
      int largo = base + (s < extra ? 1 : 0);
      double[] m = mediaTramos(c, N, t0, t0 + largo);
      for (int k = 0; k < N; k++) salida[(2 + s) * N + k] = (float) m[k];
      t0 += largo;
    }
    return salida;
  }

  private static double[] mediaTramos(double[] c, int N, int t0, int t1) {
    double[] m = new double[N];
    for (int t = t0; t < t1; t++) for (int k = 0; k < N; k++) m[k] += c[t * N + k];
    for (int k = 0; k < N; k++) m[k] /= (t1 - t0);
    return m;
  }

  List<float[]> parchesYamnet(float[] x) throws JSONException {
    JSONObject r = rasgos;
    int ventana = r.getInt("ventana"), salto = r.getInt("salto"), nfft = r.getInt("fft");
    int parche = r.getInt("parche"), saltoParche = r.getInt("salto_parche");
    double eps = r.getDouble("eps");
    int minimo = (parche - 1) * salto + ventana, saltoMuestras = saltoParche * salto;
    int n = Math.max(x.length, minimo);
    n = minimo + saltoMuestras * (int) Math.ceil((double) (n - minimo) / saltoMuestras);
    float[] s = Arrays.copyOf(x, n);
    int tramas = 1 + (n - ventana) / salto;
    float[] w = hann(ventana);
    int bins = mel.forma[0], bandas = mel.forma[1];
    float[] lm = new float[tramas * bandas];
    double[] re = new double[nfft], im = new double[nfft], mag = new double[bins];
    for (int t = 0; t < tramas; t++) {
      Arrays.fill(re, 0);
      Arrays.fill(im, 0);
      for (int i = 0; i < ventana; i++) re[i] = s[t * salto + i] * w[i];
      fft(re, im);
      for (int k = 0; k < bins; k++) mag[k] = Math.sqrt(re[k] * re[k] + im[k] * im[k]);
      for (int b = 0; b < bandas; b++) {
        double e = 0;
        for (int k = 0; k < bins; k++) e += mag[k] * mel.f[k * bandas + b];
        lm[t * bandas + b] = (float) Math.log(e + eps);
      }
    }
    int total = 1 + (tramas - parche) / saltoParche;
    List<float[]> parches = new ArrayList<float[]>();
    for (int i = 0; i < total; i++) {
      parches.add(Arrays.copyOfRange(lm, i * saltoParche * bandas, (i * saltoParche + parche) * bandas));
    }
    return parches;
  }

  // --- Red -----------------------------------------------------------------------------------

  static final class Tensor {
    float[] d;
    int[] forma;

    Tensor(int... forma) {
      this.forma = forma;
      int n = 1;
      for (int v : forma) n *= v;
      d = new float[n];
    }

    Tensor(float[] d, int[] forma) {
      this.d = d;
      this.forma = forma;
    }
  }

  static final class Nodo {
    String op, act;
    int[] x, paso, relleno, tam, forma;
    Tabla w, b, a, c;
    float aEscalar = Float.NaN, cEscalar = Float.NaN;
  }

  private static int[] enteros(JSONObject o, String clave) throws JSONException {
    JSONArray a = o.optJSONArray(clave);
    if (a == null) return null;
    int[] r = new int[a.length()];
    for (int k = 0; k < r.length; k++) r[k] = a.getInt(k);
    return r;
  }

  private static void activar(Tensor t, String f) {
    if (f == null || f.equals("lineal")) return;
    float[] x = t.d;
    if (f.equals("relu")) {
      for (int i = 0; i < x.length; i++) if (x[i] < 0) x[i] = 0;
    } else if (f.equals("relu6")) {
      for (int i = 0; i < x.length; i++) x[i] = x[i] < 0 ? 0 : x[i] > 6 ? 6 : x[i];
    } else if (f.equals("sigmoide")) {
      for (int i = 0; i < x.length; i++) x[i] = (float) (1 / (1 + Math.exp(-x[i])));
    } else if (f.equals("tanh")) {
      for (int i = 0; i < x.length; i++) x[i] = (float) Math.tanh(x[i]);
    } else if (f.equals("softmax")) {
      int C = t.forma[t.forma.length - 1];
      for (int o = 0; o < x.length; o += C) {
        float m = Float.NEGATIVE_INFINITY;
        double s = 0;
        for (int i = 0; i < C; i++) m = Math.max(m, x[o + i]);
        for (int i = 0; i < C; i++) {
          x[o + i] = (float) Math.exp(x[o + i] - m);
          s += x[o + i];
        }
        for (int i = 0; i < C; i++) x[o + i] /= s;
      }
    } else {
      throw new IllegalArgumentException("activación desconocida: " + f);
    }
  }

  private static Tensor conv(Tensor x, Nodo n, boolean profundidad) {
    int H = x.forma[0], W = x.forma[1], C = x.forma[2];
    int kh = n.w.forma[0], kw = n.w.forma[1], sh = n.paso[0], sw = n.paso[1];
    int rt = n.relleno[0], rb = n.relleno[1], rl = n.relleno[2], rr = n.relleno[3];
    int Ho = (H + rt + rb - kh) / sh + 1, Wo = (W + rl + rr - kw) / sw + 1;
    int CO = profundidad ? C : n.w.forma[3];
    Tensor y = new Tensor(Ho, Wo, CO);
    float[] w = n.w.f, xd = x.d, yd = y.d;
    float[] b = n.b != null ? n.b.f : null;
    for (int oy = 0; oy < Ho; oy++) {
      for (int ox = 0; ox < Wo; ox++) {
        int o = (oy * Wo + ox) * CO;
        if (b != null) System.arraycopy(b, 0, yd, o, CO);
        for (int ky = 0; ky < kh; ky++) {
          int iy = oy * sh - rt + ky;
          if (iy < 0 || iy >= H) continue;
          for (int kx = 0; kx < kw; kx++) {
            int ix = ox * sw - rl + kx;
            if (ix < 0 || ix >= W) continue;
            int i = (iy * W + ix) * C;
            if (profundidad) {
              int wb = (ky * kw + kx) * C;
              for (int c = 0; c < C; c++) yd[o + c] += xd[i + c] * w[wb + c];
            } else {
              for (int ci = 0; ci < C; ci++) {
                float v = xd[i + ci];
                if (v == 0) continue;
                int wb = ((ky * kw + kx) * C + ci) * CO;
                for (int co = 0; co < CO; co++) yd[o + co] += v * w[wb + co];
              }
            }
          }
        }
      }
    }
    return y;
  }

  private static Tensor maxpool(Tensor x, Nodo n) {
    int H = x.forma[0], W = x.forma[1], C = x.forma[2];
    int ph = n.tam[0], pw = n.tam[1], sh = n.paso[0], sw = n.paso[1], rt = n.relleno[0], rl = n.relleno[2];
    int Ho = (H + rt + n.relleno[1] - ph) / sh + 1, Wo = (W + rl + n.relleno[3] - pw) / sw + 1;
    Tensor y = new Tensor(Ho, Wo, C);
    Arrays.fill(y.d, Float.NEGATIVE_INFINITY);
    for (int oy = 0; oy < Ho; oy++) {
      for (int ox = 0; ox < Wo; ox++) {
        int o = (oy * Wo + ox) * C;
        for (int ky = 0; ky < ph; ky++) {
          int iy = oy * sh - rt + ky;
          if (iy < 0 || iy >= H) continue;
          for (int kx = 0; kx < pw; kx++) {
            int ix = ox * sw - rl + kx;
            if (ix < 0 || ix >= W) continue;
            int i = (iy * W + ix) * C;
            for (int c = 0; c < C; c++) if (x.d[i + c] > y.d[o + c]) y.d[o + c] = x.d[i + c];
          }
        }
      }
    }
    return y;
  }

  private static Tensor ejecutarNodo(Nodo n, Tensor[] xs) {
    Tensor x = xs[0];
    String op = n.op;
    if (op.equals("conv")) return conv(x, n, false);
    if (op.equals("dwconv")) return conv(x, n, true);
    if (op.equals("densa")) {
      int I = n.w.forma[0], O = n.w.forma[1];
      Tensor y = new Tensor(O);
      if (n.b != null) System.arraycopy(n.b.f, 0, y.d, 0, O);
      for (int i = 0; i < I; i++) {
        float v = x.d[i];
        if (v == 0) continue;
        for (int o = 0; o < O; o++) y.d[o] += v * n.w.f[i * O + o];
      }
      return y;
    }
    if (op.equals("suma")) {
      Tensor y = new Tensor(x.forma);
      for (int i = 0; i < y.d.length; i++) y.d[i] = xs[0].d[i] + xs[1].d[i];
      return y;
    }
    if (op.equals("media")) {
      int C = x.forma[x.forma.length - 1], m = x.d.length / C;
      double[] acc = new double[C];
      for (int i = 0; i < x.d.length; i++) acc[i % C] += x.d[i];
      Tensor y = new Tensor(C);
      for (int c = 0; c < C; c++) y.d[c] = (float) (acc[c] / m);
      return y;
    }
    if (op.equals("maxpool")) return maxpool(x, n);
    if (op.equals("relleno")) {
      int H = x.forma[0], W = x.forma[1], C = x.forma[2];
      int t = n.relleno[0], b = n.relleno[1], l = n.relleno[2], r = n.relleno[3];
      Tensor y = new Tensor(H + t + b, W + l + r, C);
      for (int i = 0; i < H; i++) System.arraycopy(x.d, i * W * C, y.d, ((i + t) * (W + l + r) + l) * C, W * C);
      return y;
    }
    if (op.equals("afin")) {
      Tensor y = new Tensor(x.forma);
      int C = x.forma[x.forma.length - 1];
      for (int i = 0; i < x.d.length; i++) {
        int k = i % C;
        float a = n.a != null ? n.a.f[k] : n.aEscalar, c = n.c != null ? n.c.f[k] : n.cEscalar;
        y.d[i] = x.d[i] * a + c;
      }
      return y;
    }
    if (op.equals("embedding")) {
      int V = n.w.forma[0], D = n.w.forma[1], L = x.d.length;
      Tensor y = new Tensor(L, D);
      for (int i = 0; i < L; i++) {
        int id = Math.min(Math.max((int) x.d[i], 0), V - 1);
        System.arraycopy(n.w.f, id * D, y.d, i * D, D);
      }
      return y;
    }
    if (op.equals("forma")) return new Tensor(x.d.clone(), n.forma);
    if (op.equals("act")) return new Tensor(x.d.clone(), x.forma);
    throw new IllegalArgumentException("operación desconocida: " + op);
  }

  private Tensor ejecutarRed(float[] entrada) {
    Tensor[] valores = new Tensor[nodos.size() + 1];
    valores[0] = new Tensor(entrada, entradaRed);
    for (int k = 0; k < nodos.size(); k++) {
      Nodo n = nodos.get(k);
      Tensor[] xs = new Tensor[n.x.length];
      for (int j = 0; j < xs.length; j++) xs[j] = valores[n.x[j]];
      Tensor y = ejecutarNodo(n, xs);
      activar(y, n.act);
      valores[k + 1] = y;
    }
    return valores[nodos.size()];
  }

  // --- Modelo --------------------------------------------------------------------------------

  public final String tipo;
  public final String[] clases;
  private final JSONObject rasgos;
  private final String tipoRasgos;
  private final JSONObject cabeza;
  private final String tipoCabeza;
  private final List<Nodo> nodos = new ArrayList<Nodo>();
  private int[] entradaRed;
  private Map<String, Integer> indice;
  private Tabla idf, mel, w, b, memoria, etiquetas, media, escala, vectores, coef, sesgo, probA, probB;
  private int[] clasesVistas, nVectores;
  private List<Tabla[]> arboles;
  private Tabla vMedia, vEscala;
  private Tabla fVectores, fEscalas;
  private float[][] banco;

  public Motor(String json) throws JSONException {
    JSONObject d = new JSONObject(json);
    if (!"entrenamodelosml".equals(d.optString("formato")) || d.optInt("version", 99) > VERSION_FORMATO) {
      throw new JSONException("No es un modelo de EntrenaModelosML compatible con este motor");
    }
    tipo = d.getString("tipo");
    JSONArray c = d.getJSONArray("clases");
    clases = new String[c.length()];
    for (int k = 0; k < clases.length; k++) clases[k] = c.getString(k);
    rasgos = d.getJSONObject("rasgos");
    tipoRasgos = rasgos.getString("tipo");
    if (tipoRasgos.equals("bolsa")) {
      indice = new HashMap<String, Integer>();
      JSONArray v = rasgos.getJSONArray("vocabulario");
      for (int k = 0; k < v.length(); k++) indice.put(v.getString(k), k);
      idf = tabla(objeto(rasgos, "idf"));
    } else if (tipoRasgos.equals("secuencia")) {
      indice = new HashMap<String, Integer>();
      JSONObject v = rasgos.getJSONObject("vocabulario");
      for (Iterator<String> it = v.keys(); it.hasNext(); ) {
        String k = it.next();
        indice.put(k, v.getInt(k));
      }
    } else if (tipoRasgos.equals("frases")) {
      indice = new HashMap<String, Integer>();
      JSONArray v = rasgos.getJSONArray("vocabulario");
      for (int k = 0; k < v.length(); k++) indice.put(v.getString(k), k);
      fVectores = tabla(rasgos.getJSONObject("vectores"));
      fEscalas = tabla(rasgos.getJSONObject("escalas"));
    } else if (tipoRasgos.equals("yamnet")) {
      mel = tabla(rasgos.getJSONObject("mel"));
    } else if (tipoRasgos.equals("vector")) {
      vMedia = tabla(rasgos.getJSONObject("media"));
      vEscala = tabla(rasgos.getJSONObject("escala"));
    }
    JSONObject red = objeto(d, "red");
    if (red != null) {
      entradaRed = enteros(red, "entrada");
      JSONArray ns = red.getJSONArray("nodos");
      for (int k = 0; k < ns.length(); k++) {
        JSONObject o = ns.getJSONObject(k);
        Nodo n = new Nodo();
        n.op = o.getString("op");
        n.act = o.isNull("act") ? null : o.optString("act", null);
        n.x = enteros(o, "x");
        n.paso = enteros(o, "paso");
        n.relleno = enteros(o, "relleno");
        n.tam = enteros(o, "tam");
        n.forma = enteros(o, "forma");
        n.w = tabla(objeto(o, "w"));
        n.b = tabla(objeto(o, "b"));
        if (o.has("a")) {
          if (o.optJSONObject("a") != null) n.a = tabla(o.getJSONObject("a"));
          else n.aEscalar = (float) o.getDouble("a");
        }
        if (o.has("c")) {
          if (o.optJSONObject("c") != null) n.c = tabla(o.getJSONObject("c"));
          else n.cEscalar = (float) o.getDouble("c");
        }
        nodos.add(n);
      }
    }
    cabeza = d.getJSONObject("cabeza");
    tipoCabeza = cabeza.getString("tipo");
    if (tipoCabeza.equals("lineal")) {
      w = tabla(cabeza.getJSONObject("w"));
      b = tabla(cabeza.getJSONObject("b"));
    } else if (tipoCabeza.equals("knn")) {
      memoria = tabla(cabeza.getJSONObject("memoria"));
      etiquetas = tabla(cabeza.getJSONObject("etiquetas"));
    } else if (tipoCabeza.equals("bosque")) {
      arboles = new ArrayList<Tabla[]>();
      JSONArray as = cabeza.getJSONArray("arboles");
      for (int k = 0; k < as.length(); k++) {
        JSONObject a = as.getJSONObject(k);
        arboles.add(new Tabla[] {tabla(a.getJSONObject("izq")), tabla(a.getJSONObject("der")),
            tabla(a.getJSONObject("rasgo")), tabla(a.getJSONObject("umbral")), tabla(a.getJSONObject("valor"))});
      }
      clasesVistas = enteros(cabeza, "clases_vistas");
    } else if (tipoCabeza.equals("svm")) {
      media = tabla(cabeza.getJSONObject("media"));
      escala = tabla(cabeza.getJSONObject("escala"));
      vectores = tabla(cabeza.getJSONObject("vectores"));
      coef = tabla(cabeza.getJSONObject("coef"));
      sesgo = tabla(cabeza.getJSONObject("sesgo"));
      probA = tabla(cabeza.getJSONObject("prob_a"));
      probB = tabla(cabeza.getJSONObject("prob_b"));
      nVectores = enteros(cabeza, "n_vectores");
      clasesVistas = enteros(cabeza, "clases_vistas");
    }
  }

  /** Cuántos números lleva cada fila (0 si no es un modelo de números). */
  public int dimension() {
    return tipoRasgos.equals("vector") ? rasgos.optInt("dimension") : 0;
  }

  /** Nombres de las columnas de un modelo de números (vacío si no lo es). */
  public String[] columnas() throws JSONException {
    if (!tipoRasgos.equals("vector")) return new String[0];
    JSONArray c = rasgos.getJSONArray("columnas");
    String[] s = new String[c.length()];
    for (int k = 0; k < s.length; k++) s[k] = c.getString(k);
    return s;
  }

  /**
   * Fila de números en texto, como la plataforma: «1.5,2,3» (comas o espacios) o, con punto y coma
   * o tabuladores, coma decimal: «1,5;2;3».
   */
  public static float[] leerNumeros(String texto) {
    String t = texto.trim().split("\\r?\\n")[0].trim();
    String[] celdas;
    if (t.indexOf(';') >= 0 || t.indexOf('\t') >= 0) {
      celdas = t.replace('\t', ';').split(";", -1);
      for (int k = 0; k < celdas.length; k++) celdas[k] = celdas[k].replace(',', '.');
    } else {
      celdas = t.indexOf(',') >= 0 ? t.split(",", -1) : t.split("\\s+");
    }
    float[] v = new float[celdas.length];
    for (int k = 0; k < celdas.length; k++) {
      double d = Double.parseDouble(celdas[k].trim());
      if (Double.isNaN(d) || Double.isInfinite(d)) throw new NumberFormatException(celdas[k]);
      v[k] = (float) d;
    }
    return v;
  }

  /** Lado de las imágenes que espera el modelo (0 si no es de imágenes). */
  public int lado() {
    return tipoRasgos.equals("imagen") ? rasgos.optInt("lado") : 0;
  }

  /**
   * Probabilidad de cada clase. entrada: String (texto), Imagen o float[] lado×lado×c ya preparada
   * (imagen), float[] con 1 s de sonido a 16 kHz (audio), o una fila de números (float[], double[],
   * una lista de números o un texto «1.5, 2, 3»).
   */
  public double[] probabilidades(Object entrada) throws JSONException {
    int nc = clases.length;
    Map<Integer, Double> disperso = null;
    float[] x = null;
    if (tipoRasgos.equals("bolsa")) {
      disperso = new HashMap<Integer, Double>();
      for (String t : tokenizar((String) entrada)) {
        Integer i = indice.get(t);
        if (i != null) disperso.put(i, disperso.containsKey(i) ? disperso.get(i) + 1 : 1.0);
      }
      if (idf != null) for (Map.Entry<Integer, Double> e : disperso.entrySet()) e.setValue(e.getValue() * idf.f[e.getKey()]);
      if (rasgos.optBoolean("norma_l2") && !disperso.isEmpty()) {
        double n = 0;
        for (double v : disperso.values()) n += v * v;
        n = Math.sqrt(n);
        for (Map.Entry<Integer, Double> e : disperso.entrySet()) e.setValue(e.getValue() / n);
      }
    } else if (tipoRasgos.equals("frases")) {
      int d = rasgos.getInt("dimension");
      List<Integer> ids = subpalabras((String) entrada, indice, rasgos.getInt("desconocida"), rasgos.optInt("max_caracteres", 100));
      double[] s = new double[d];
      for (int id : ids) {
        double e = fEscalas.f[id];
        for (int k = 0; k < d; k++) s[k] += fVectores.i[id * d + k] * e;
      }
      double n = 0;
      for (int k = 0; k < d; k++) {
        if (!ids.isEmpty()) s[k] /= ids.size();
        n += s[k] * s[k];
      }
      n = Math.sqrt(n);
      x = new float[d];
      for (int k = 0; k < d; k++) x[k] = (float) (n > 0 ? s[k] / n : s[k]);
    } else if (tipoRasgos.equals("secuencia")) {
      int largo = rasgos.getInt("largo");
      x = new float[largo];
      Arrays.fill(x, rasgos.getInt("relleno"));
      List<String> tokens = tokenizar((String) entrada);
      for (int k = 0; k < Math.min(largo, tokens.size()); k++) {
        Integer id = indice.get(tokens.get(k));
        x[k] = id != null ? id : rasgos.getInt("desconocida");
      }
    } else if (tipoRasgos.equals("imagen")) {
      float[] pix = entrada instanceof Imagen
          ? prepararImagen((Imagen) entrada, rasgos.getInt("lado"), rasgos.getBoolean("gris")) : (float[]) entrada;
      float e = (float) rasgos.getDouble("escala"), dsp = (float) rasgos.getDouble("desplazamiento");
      x = new float[pix.length];
      for (int k = 0; k < pix.length; k++) x[k] = pix[k] * e + dsp;
    } else if (tipoRasgos.equals("log_mel")) {
      x = logMel(ajustarAudio((float[]) entrada));
      if (rasgos.has("media")) {
        float m = (float) rasgos.getDouble("media"), s = (float) rasgos.getDouble("desviacion");
        for (int k = 0; k < x.length; k++) x[k] = (x[k] - m) / s;
      }
    } else if (tipoRasgos.equals("mfcc")) {
      x = mfcc(ajustarAudio((float[]) entrada));
    } else if (tipoRasgos.equals("yamnet")) {
      List<float[]> parches = parchesYamnet(ajustarAudio((float[]) entrada));
      float[] suma = null;
      for (float[] p : parches) {
        float[] s = ejecutarRed(p).d;
        if (suma == null) suma = new float[s.length];
        for (int k = 0; k < s.length; k++) suma[k] += s[k] / parches.size();
      }
      x = suma;
    } else if (tipoRasgos.equals("vector")) {
      float[] v;
      if (entrada instanceof String) v = leerNumeros((String) entrada);
      else if (entrada instanceof double[]) {
        double[] dd = (double[]) entrada;
        v = new float[dd.length];
        for (int k = 0; k < dd.length; k++) v[k] = (float) dd[k];
      } else if (entrada instanceof List) {
        List<?> l = (List<?>) entrada;
        v = new float[l.size()];
        for (int k = 0; k < v.length; k++) {
          Object o = l.get(k);
          v[k] = o instanceof Number ? ((Number) o).floatValue() : (float) Double.parseDouble(o.toString().trim().replace(',', '.'));
        }
      } else v = (float[]) entrada;
      int dim = rasgos.getInt("dimension");
      if (v.length != dim) throw new JSONException("la fila debe tener " + dim + " números");
      x = new float[dim];
      for (int k = 0; k < dim; k++) x[k] = (v[k] - vMedia.f[k]) / vEscala.f[k];
    } else {
      throw new JSONException("rasgos desconocidos: " + tipoRasgos);
    }
    if (!nodos.isEmpty() && !tipoRasgos.equals("yamnet")) x = ejecutarRed(x).d;

    double[] p = new double[nc];
    if (tipoCabeza.equals("ninguna")) {
      for (int k = 0; k < nc; k++) p[k] = x[k];
    } else if (tipoCabeza.equals("lineal")) {
      double[] z = new double[nc];
      for (int k = 0; k < nc; k++) z[k] = b.f[k];
      if (disperso != null) {
        for (Map.Entry<Integer, Double> e : disperso.entrySet()) {
          for (int k = 0; k < nc; k++) z[k] += e.getValue() * w.f[e.getKey() * nc + k];
        }
      } else {
        for (int i = 0; i < x.length; i++) {
          if (x[i] == 0) continue;
          for (int k = 0; k < nc; k++) z[k] += x[i] * w.f[i * nc + k];
        }
      }
      p = softmax(z);
    } else if (tipoCabeza.equals("knn") && "euclidea".equals(cabeza.optString("metrica"))) {
      int N = memoria.forma[0], D = memoria.forma[1];
      final double[] dist = new double[N];
      Integer[] orden = new Integer[N];
      for (int j = 0; j < N; j++) {
        double s = 0;
        for (int i = 0; i < D; i++) {
          double e = (double) memoria.f[j * D + i] - (double) x[i];
          s += e * e;
        }
        dist[j] = Math.sqrt(s);
        orden[j] = j;
      }
      Arrays.sort(orden, new java.util.Comparator<Integer>() {
        @Override
        public int compare(Integer a1, Integer a2) {
          return dist[a1] != dist[a2] ? Double.compare(dist[a1], dist[a2]) : a1 - a2;
        }
      });
      int k = Math.min(cabeza.getInt("k"), N);
      double total = 0;
      for (int j = 0; j < k; j++) {
        double v = 1.0 / (dist[orden[j]] + 1e-6);
        p[etiquetas.i[orden[j]]] += v;
        total += v;
      }
      for (int c = 0; c < nc; c++) p[c] /= total;
    } else if (tipoCabeza.equals("knn")) {
      int N = memoria.forma[0], D = memoria.forma[1];
      double norma = 0;
      for (int i = 0; i < D; i++) norma += x[i] * x[i];
      norma = Math.max(Math.sqrt(norma), 1e-9);
      final float[] sim = new float[N];
      Integer[] orden = new Integer[N];
      for (int j = 0; j < N; j++) {
        float s = 0;
        for (int i = 0; i < D; i++) s += memoria.f[j * D + i] * x[i];
        sim[j] = (float) (s / norma);
        orden[j] = j;
      }
      Arrays.sort(orden, new java.util.Comparator<Integer>() {
        @Override
        public int compare(Integer a1, Integer a2) {
          return sim[a2] != sim[a1] ? Float.compare(sim[a2], sim[a1]) : a1 - a2;
        }
      });
      int k = Math.min(cabeza.getInt("k"), N);
      double total = 0;
      for (int j = 0; j < k; j++) {
        double v = Math.max(sim[orden[j]], 0) + 1e-6;
        p[etiquetas.i[orden[j]]] += v;
        total += v;
      }
      for (int c = 0; c < nc; c++) p[c] /= total;
    } else if (tipoCabeza.equals("bosque")) {
      int nv = clasesVistas.length;
      for (Tabla[] a : arboles) {
        int i = 0;
        while (a[0].i[i] >= 0) i = x[a[2].i[i]] <= a[3].f[i] ? a[0].i[i] : a[1].i[i];
        for (int c = 0; c < nv; c++) p[clasesVistas[c]] += a[4].f[i * nv + c] / arboles.size();
      }
    } else if (tipoCabeza.equals("svm")) {
      double[] parcial = svm(x);
      for (int c = 0; c < clasesVistas.length; c++) p[clasesVistas[c]] = parcial[c];
    } else {
      throw new JSONException("cabeza desconocida: " + tipoCabeza);
    }
    return p;
  }

  private static double[] softmax(double[] z) {
    double m = Double.NEGATIVE_INFINITY, s = 0;
    for (double v : z) m = Math.max(m, v);
    double[] e = new double[z.length];
    for (int k = 0; k < z.length; k++) {
      e[k] = Math.exp(z[k] - m);
      s += e[k];
    }
    for (int k = 0; k < z.length; k++) e[k] /= s;
    return e;
  }

  private double[] svm(float[] x) {
    int D = media.f.length, nv = vectores.forma[0], n = nVectores.length;
    double[] xs = new double[D];
    for (int d = 0; d < D; d++) xs[d] = (x[d] - media.f[d]) / escala.f[d];
    double gamma = cabeza.optDouble("gamma");
    double[] k = new double[nv];
    for (int v = 0; v < nv; v++) {
      double s = 0;
      for (int d = 0; d < D; d++) {
        double t = vectores.f[v * D + d] - xs[d];
        s += t * t;
      }
      k[v] = Math.exp(-gamma * s);
    }
    int[] inicio = new int[n + 1];
    for (int i = 0; i < n; i++) inicio[i + 1] = inicio[i] + nVectores[i];
    double[][] r = new double[n][n];
    int p = 0;
    for (int i = 0; i < n; i++) {
      for (int j = i + 1; j < n; j++) {
        double dec = sesgo.f[p];
        for (int v = inicio[i]; v < inicio[i + 1]; v++) dec += coef.f[(j - 1) * nv + v] * k[v];
        for (int v = inicio[j]; v < inicio[j + 1]; v++) dec += coef.f[i * nv + v] * k[v];
        double f = dec * probA.f[p] + probB.f[p];
        double q = f >= 0 ? Math.exp(-f) / (1 + Math.exp(-f)) : 1 / (1 + Math.exp(f));
        r[i][j] = Math.min(Math.max(q, 1e-7), 1 - 1e-7);
        r[j][i] = 1 - r[i][j];
        p++;
      }
    }
    double[][] Q = new double[n][n];
    for (int t = 0; t < n; t++) {
      for (int j = 0; j < n; j++) {
        if (j != t) {
          Q[t][t] += r[j][t] * r[j][t];
          Q[t][j] = -r[j][t] * r[t][j];
        }
      }
    }
    double[] pr = new double[n], Qp = new double[n];
    Arrays.fill(pr, 1.0 / n);
    for (int it = 0; it < Math.max(100, n); it++) {
      double pQp = 0;
      for (int t = 0; t < n; t++) {
        Qp[t] = 0;
        for (int j = 0; j < n; j++) Qp[t] += Q[t][j] * pr[j];
        pQp += pr[t] * Qp[t];
      }
      double error = 0;
      for (int t = 0; t < n; t++) error = Math.max(error, Math.abs(Qp[t] - pQp));
      if (error < 0.005 / n) break;
      for (int t = 0; t < n; t++) {
        double diff = (-Qp[t] + pQp) / Q[t][t];
        pr[t] += diff;
        pQp = (pQp + diff * (diff * Q[t][t] + 2 * Qp[t])) / (1 + diff) / (1 + diff);
        for (int j = 0; j < n; j++) {
          Qp[j] = (Qp[j] + diff * Q[t][j]) / (1 + diff);
          pr[j] /= (1 + diff);
        }
      }
    }
    return pr;
  }

  /** Índice de la clase más probable. */
  public static int mejor(double[] p) {
    int m = 0;
    for (int k = 1; k < p.length; k++) if (p[k] > p[m]) m = k;
    return m;
  }
}
