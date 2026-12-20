import es.entrenamodelosml.ClasificadorLineal;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Paths;

/** Lee un modelo JSON y frases (una por línea) y escribe las probabilidades. */
public class PruebaJVM {
  public static void main(String[] a) throws Exception {
    ClasificadorLineal m = new ClasificadorLineal(new String(Files.readAllBytes(Paths.get(a[0])), StandardCharsets.UTF_8));
    for (String f : Files.readAllLines(Paths.get(a[1]), StandardCharsets.UTF_8)) {
      double[] p = m.clasificar(f);
      StringBuilder sb = new StringBuilder();
      for (int c = 0; c < p.length; c++) sb.append(c > 0 ? " " : "").append(p[c]);
      System.out.println(sb);
    }
  }
}
