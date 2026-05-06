export const generatePlan = async (data) => {
  const response = await fetch("http://localhost:8000/generate-plan", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(data),
  });

  if (!response.ok) {
    let errorMessage = "Failed to generate plan";
    try {
      const errorData = await response.json();
      errorMessage = JSON.stringify(errorData.detail) || errorMessage;
    } catch(e) {}
    throw new Error(errorMessage);
  }

  return response.json();
};

export const sendFeedback = async (data) => {
  const response = await fetch("http://localhost:8000/feedback", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(data),
  });

  if (!response.ok) {
    throw new Error("Failed to send feedback");
  }

  return response.json();
};
