"""
Projede Karşılaştırılan 2 Derin Öğrenme Mimarisi (TensorFlow / Keras):
  1) 2D-CNN: Log-Mel Spektrogramı 2 boyutlu görüntü gibi işleyen klasik Evrişimli Sinir Ağı.
  2) CRNN + Attention: 2D-CNN (frekans desenleri) + BiGRU (zamansal periyodiklik) +
     Temporal Attention (arızanın belirgin olduğu zaman adımlarına ağırlık verme).
"""

import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers


@keras.utils.register_keras_serializable(package="mafaulda")
class TemporalAttention(layers.Layer):
    """
    Zaman adımları üzerinde öğrenilebilir ağırlıklı özetleme (Attention) katmanı.
    Girdi : (batch, zaman_adimi, ozellik)
    Çıktı : (batch, ozellik)
    """

    def __init__(self, units: int = 64, **kwargs):
        super().__init__(**kwargs)
        self.units = units

    def build(self, input_shape):
        feat_dim = int(input_shape[-1])
        self.W = self.add_weight(
            name="att_W", shape=(feat_dim, self.units), initializer="glorot_uniform", trainable=True
        )
        self.b = self.add_weight(
            name="att_b", shape=(self.units,), initializer="zeros", trainable=True
        )
        self.v = self.add_weight(
            name="att_v", shape=(self.units, 1), initializer="glorot_uniform", trainable=True
        )
        super().build(input_shape)

    def call(self, x):
        # Her zaman adımı için önem skoru hesapla ve Softmax ile ağırlığa çevir
        score = tf.matmul(tf.tanh(tf.matmul(x, self.W) + self.b), self.v)  # (batch, T, 1)
        weights = tf.nn.softmax(score, axis=1)                              # (batch, T, 1)
        return tf.reduce_sum(x * weights, axis=1)                           # (batch, feat)

    def get_config(self):
        cfg = super().get_config()
        cfg.update({"units": self.units})
        return cfg


def build_cnn2d(input_shape: tuple[int, int, int], num_classes: int = 6) -> keras.Model:
    """
    Model 1: 2D-CNN
    Log-Mel Spektrogramdan 4 evrişim bloğu ile zaman-frekans örüntülerini çıkarır.
    """
    inp = keras.Input(shape=input_shape, name="log_mel_input")
    x = layers.GaussianNoise(0.03)(inp)

    for filters in (32, 64, 128, 128):
        x = layers.Conv2D(filters, (3, 3), padding="same", use_bias=False)(x)
        x = layers.BatchNormalization()(x)
        x = layers.ReLU()(x)
        x = layers.MaxPooling2D((2, 2))(x)
        x = layers.Dropout(0.15)(x)

    x = layers.GlobalAveragePooling2D()(x)
    x = layers.Dense(64, activation="relu")(x)
    x = layers.Dropout(0.30)(x)
    out = layers.Dense(num_classes, activation="softmax", name="fault_probs")(x)
    return keras.Model(inp, out, name="CNN2D")


def build_crnn_attention(input_shape: tuple[int, int, int], num_classes: int = 6) -> keras.Model:
    """
    Model 2 (Önerilen Mimari): CRNN + Attention (2D-CNN + BiGRU + Temporal Attention)
    - 2D-CNN katmanları lokal frekans/harmonik özellikleri çıkarır.
    - BiGRU katmanı dönen makinenin zaman içindeki periyodik davranışını çift yönlü öğrenir.
    - Temporal Attention katmanı kritik zaman adımlarını öne çıkarır.
    """
    inp = keras.Input(shape=input_shape, name="log_mel_input")
    x = layers.GaussianNoise(0.03)(inp)

    # Blok 1
    x = layers.Conv2D(32, (3, 3), padding="same", use_bias=False)(x)
    x = layers.BatchNormalization()(x)
    x = layers.ReLU()(x)
    x = layers.MaxPooling2D((2, 2))(x)

    # Blok 2
    x = layers.Conv2D(64, (3, 3), padding="same", use_bias=False)(x)
    x = layers.BatchNormalization()(x)
    x = layers.ReLU()(x)
    x = layers.MaxPooling2D((2, 2))(x)
    x = layers.Dropout(0.15)(x)

    # Blok 3 (Frekansı 4x azaltırken zaman çözünürlüğünü koru -> BiGRU için)
    x = layers.Conv2D(128, (3, 3), padding="same", use_bias=False)(x)
    x = layers.BatchNormalization()(x)
    x = layers.ReLU()(x)
    x = layers.MaxPooling2D((4, 1))(x)
    x = layers.Dropout(0.20)(x)

    # (batch, frekans, zaman, kanal) -> (batch, zaman, frekans * kanal)
    x = layers.Permute((2, 1, 3))(x)
    x = layers.Reshape((x.shape[1], x.shape[2] * x.shape[3]))(x)

    # Zamansal modelleme + Dikkat mekanizması
    x = layers.Bidirectional(layers.GRU(64, return_sequences=True, dropout=0.20))(x)
    x = TemporalAttention(units=64, name="temporal_attention")(x)

    x = layers.Dense(64, activation="relu")(x)
    x = layers.Dropout(0.30)(x)
    out = layers.Dense(num_classes, activation="softmax", name="fault_probs")(x)
    return keras.Model(inp, out, name="CRNN_Attention")


def get_model(name: str, input_shape: tuple[int, int, int], num_classes: int = 6) -> keras.Model:
    if name == "cnn2d":
        return build_cnn2d(input_shape, num_classes)
    if name == "crnn_attention":
        return build_crnn_attention(input_shape, num_classes)
    raise ValueError(f"Bilinmeyen model: {name}. Seçenekler: 'cnn2d', 'crnn_attention'")
