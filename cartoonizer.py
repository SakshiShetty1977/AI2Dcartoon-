import cv2
import numpy as np
import matplotlib.pyplot as plt


def cartoonize(image_path):

    # ---------------------------------------------------
    # Read image
    # ---------------------------------------------------
    img = cv2.imread(image_path)

    if img is None:
        raise ValueError("Image not found")

    img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

    # ---------------------------------------------------
    # Resize
    # ---------------------------------------------------
    h, w = img.shape[:2]

    if w > 1200:
        scale = 1200 / w

        img = cv2.resize(
            img,
            (int(w * scale), int(h * scale)),
            interpolation=cv2.INTER_AREA
        )

    # ---------------------------------------------------
    # STEP 1:
    # Preserve major structures
    # ---------------------------------------------------
    smooth = img.copy()

    for _ in range(2):
        smooth = cv2.bilateralFilter(
            smooth,
            d=9,
            sigmaColor=75,
            sigmaSpace=75
        )

    # ---------------------------------------------------
    # STEP 2:
    # Mean shift segmentation
    # Gives animation-style regions
    # ---------------------------------------------------
    smooth = cv2.pyrMeanShiftFiltering(
        smooth,
        sp=16,
        sr=32
    )

    # ---------------------------------------------------
    # STEP 3:
    # Advanced color quantization
    # ---------------------------------------------------
    data = smooth.reshape((-1, 3))
    data = np.float32(data)

    K = 9

    criteria = (
        cv2.TERM_CRITERIA_EPS +
        cv2.TERM_CRITERIA_MAX_ITER,
        30,
        0.2
    )

    _, labels, centers = cv2.kmeans(
        data,
        K,
        None,
        criteria,
        5,
        cv2.KMEANS_PP_CENTERS
    )

    centers = np.uint8(centers)

    quantized = centers[labels.flatten()]
    quantized = quantized.reshape(smooth.shape)

    # ---------------------------------------------------
    # STEP 4:
    # Anime-style vibrant colors
    # ---------------------------------------------------
    hsv = cv2.cvtColor(
        quantized,
        cv2.COLOR_RGB2HSV
    ).astype(np.float32)

    hsv[:, :, 1] *= 1.18
    hsv[:, :, 2] *= 1.08

    hsv[:, :, 1] = np.clip(hsv[:, :, 1], 0, 255)
    hsv[:, :, 2] = np.clip(hsv[:, :, 2], 0, 255)

    cartoon = cv2.cvtColor(
        hsv.astype(np.uint8),
        cv2.COLOR_HSV2RGB
    )

    # ---------------------------------------------------
    # STEP 5:
    # Clean line-art outlines
    # ---------------------------------------------------
    gray = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)

    gray = cv2.GaussianBlur(gray, (3, 3), 0)

    edges = cv2.Canny(
        gray,
        threshold1=90,
        threshold2=180
    )

    # thinner anime-style outlines
    kernel = np.ones((1, 1), np.uint8)

    edges = cv2.dilate(
        edges,
        kernel,
        iterations=1
    )

    # remove tiny noise
    edges = cv2.medianBlur(edges, 3)

    # ---------------------------------------------------
    # STEP 6:
    # Draw clean black outlines
    # ---------------------------------------------------
    cartoon[edges > 0] = [15, 15, 15]

    # ---------------------------------------------------
    # STEP 7:
    # Soft anime skin smoothing
    # ---------------------------------------------------
    cartoon = cv2.bilateralFilter(
        cartoon,
        d=5,
        sigmaColor=35,
        sigmaSpace=35
    )

    # ---------------------------------------------------
    # STEP 8:
    # Light sharpening
    # ---------------------------------------------------
    kernel = np.array([
        [0, -1, 0],
        [-1, 5.2, -1],
        [0, -1, 0]
    ])

    cartoon = cv2.filter2D(
        cartoon,
        -1,
        kernel
    )

    # ---------------------------------------------------
    # STEP 9:
    # Final cleanup
    # ---------------------------------------------------
    cartoon = np.clip(
        cartoon,
        0,
        255
    ).astype(np.uint8)

    return cartoon


# -------------------------------------------------------
# MAIN
# -------------------------------------------------------
if __name__ == "__main__":

    IMAGE_PATH = "test_image.jpg"

    original = cv2.imread(IMAGE_PATH)
    original = cv2.cvtColor(original, cv2.COLOR_BGR2RGB)

    result = cartoonize(IMAGE_PATH)

    fig, axes = plt.subplots(
        1,
        2,
        figsize=(16, 8)
    )

    axes[0].imshow(original)
    axes[0].set_title("Original")
    axes[0].axis("off")

    axes[1].imshow(result)
    axes[1].set_title("Advanced Cartoon Style")
    axes[1].axis("off")

    plt.tight_layout()
    plt.show()