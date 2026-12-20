package es.entrenamodelosml;

import java.io.ByteArrayOutputStream;
import java.io.InputStream;

import com.google.appinventor.components.annotations.DesignerComponent;
import com.google.appinventor.components.annotations.DesignerProperty;
import com.google.appinventor.components.annotations.PropertyCategory;
import com.google.appinventor.components.annotations.SimpleEvent;
import com.google.appinventor.components.annotations.SimpleFunction;
import com.google.appinventor.components.annotations.SimpleObject;
import com.google.appinventor.components.annotations.SimpleProperty;
import com.google.appinventor.components.common.ComponentCategory;
import com.google.appinventor.components.common.PropertyTypeConstants;
import com.google.appinventor.components.runtime.AndroidNonvisibleComponent;
import com.google.appinventor.components.runtime.ComponentContainer;
import com.google.appinventor.components.runtime.EventDispatcher;
import com.google.appinventor.components.runtime.util.YailDictionary;

/**
 * Extensión de App Inventor que ejecuta modelos entrenados en EntrenaModelosML.
 * Prueba de concepto (fase 0): modelos de texto lineales, sin conexión.
 */
@DesignerComponent(version = 1,
    description = "Reconoce textos con un modelo entrenado en EntrenaModelosML. "
        + "Sube el archivo del modelo (.json) a los Medios del proyecto.",
    category = ComponentCategory.EXTENSION, nonVisible = true,
    iconName = "images/extension.png")
@SimpleObject(external = true)
public class EntrenaModelosML extends AndroidNonvisibleComponent {
  private String archivoModelo = "";
  private ClasificadorLineal modelo;

  public EntrenaModelosML(ComponentContainer container) {
    super(container.$form());
  }

  @DesignerProperty(editorType = PropertyTypeConstants.PROPERTY_TYPE_ASSET, defaultValue = "")
  @SimpleProperty(description = "Archivo del modelo descargado de EntrenaModelosML.",
      category = PropertyCategory.BEHAVIOR)
  public void ArchivoModelo(String archivo) {
    archivoModelo = archivo;
    modelo = null;
  }

  @SimpleProperty(category = PropertyCategory.BEHAVIOR)
  public String ArchivoModelo() {
    return archivoModelo;
  }

  private ClasificadorLineal cargar() throws Exception {
    if (modelo == null) {
      InputStream in = form.openAsset(archivoModelo);
      ByteArrayOutputStream out = new ByteArrayOutputStream();
      byte[] buf = new byte[8192];
      for (int n; (n = in.read(buf)) > 0; ) out.write(buf, 0, n);
      in.close();
      modelo = new ClasificadorLineal(out.toString("UTF-8"));
    }
    return modelo;
  }

  @SimpleFunction(description = "Clasifica un texto. El resultado llega en el evento TextoReconocido.")
  public void ReconocerTexto(String texto) {
    try {
      ClasificadorLineal m = cargar();
      double[] p = m.clasificar(texto);
      YailDictionary confianzas = new YailDictionary();
      int mejor = 0;
      for (int c = 0; c < p.length; c++) {
        confianzas.put(m.clases[c], Math.round(p[c] * 1000) / 10.0);
        if (p[c] > p[mejor]) mejor = c;
      }
      TextoReconocido(m.clases[mejor], Math.round(p[mejor] * 1000) / 10.0, confianzas);
    } catch (Exception e) {
      Error(e.getMessage() == null ? e.toString() : e.getMessage());
    }
  }

  @SimpleEvent(description = "Clase reconocida, su confianza (%) y las confianzas de todas las clases.")
  public void TextoReconocido(String clase, double confianza, YailDictionary confianzas) {
    EventDispatcher.dispatchEvent(this, "TextoReconocido", clase, confianza, confianzas);
  }

  @SimpleEvent(description = "Se produjo un error al cargar el modelo o al reconocer.")
  public void Error(String mensaje) {
    EventDispatcher.dispatchEvent(this, "Error", mensaje);
  }
}
