package es.entrenamodelosml;

/** Lectura de archivos WAV PCM (8, 16 o 32 bits, mono o estéreo) a muestras float de una frecuencia. */
public final class Wav {
  private Wav() {
  }

  private static int le16(byte[] b, int p) {
    return (b[p] & 0xff) | ((b[p + 1] & 0xff) << 8);
  }

  private static int le32(byte[] b, int p) {
    return le16(b, p) | (le16(b, p + 2) << 16);
  }

  public static float[] leer(byte[] b, int frecuenciaSalida) throws Exception {
    if (b.length < 12 || b[0] != 'R' || b[1] != 'I' || b[2] != 'F' || b[3] != 'F') {
      throw new Exception("WAV");
    }
    int canales = 1, frecuencia = frecuenciaSalida, bits = 16, inicio = -1, largo = 0;
    for (int p = 12; p + 8 <= b.length; ) {
      String id = new String(b, p, 4, "US-ASCII");
      int tam = le32(b, p + 4);
      if (id.equals("fmt ")) {
        canales = le16(b, p + 10);
        frecuencia = le32(b, p + 12);
        bits = le16(b, p + 22);
      } else if (id.equals("data")) {
        inicio = p + 8;
        largo = Math.min(tam, b.length - inicio);
        break;
      }
      p += 8 + tam + (tam & 1);
    }
    if (inicio < 0) throw new Exception("WAV");
    int bytes = bits / 8, n = largo / (bytes * canales);
    float[] x = new float[n];
    for (int i = 0; i < n; i++) {
      float s = 0;
      for (int c = 0; c < canales; c++) {
        int p = inicio + (i * canales + c) * bytes;
        float v;
        if (bytes == 1) v = ((b[p] & 0xff) - 128) / 128f;
        else if (bytes == 2) v = ((short) le16(b, p)) / 32768f;
        else v = le32(b, p) / 2147483648f;
        s += v;
      }
      x[i] = s / canales;
    }
    if (frecuencia == frecuenciaSalida) return x;
    // Interpolación lineal (como numpy.interp en motor.py).
    int m = (int) ((long) n * frecuenciaSalida / frecuencia);
    float[] y = new float[m];
    for (int i = 0; i < m; i++) {
      double t = (double) i * frecuencia / frecuenciaSalida;
      int a = (int) t;
      double f = t - a;
      y[i] = a + 1 < n ? (float) (x[a] * (1 - f) + x[a + 1] * f) : x[Math.min(a, n - 1)];
    }
    return y;
  }
}
