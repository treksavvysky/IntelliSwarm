import PyPDF2

def extract_text_from_pdf(file_path):
    """
    Extracts and prints text from each page of a PDF file.

    Parameters:
    - file_path (str): The path to the PDF file to be processed.

    Returns:
    None
    """
    # Open the PDF file
    with open(file_path, 'rb') as file:
        reader = PyPDF2.PdfReader(file)

        # Iterate through each page
        for page in reader.pages:
            # Extract text from the page
            text = page.extract_text()
            print(text)

# Example usage
# extract_text_from_pdf('file.pdf')