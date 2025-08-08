package main

import (
	"fmt"
	"net/http"
	"os"
	"os/exec"
	"path/filepath"

	"github.com/gin-gonic/gin"
)

func main() {
	router := gin.Default()
	router.LoadHTMLGlob("templates/*")

	// Make sure files/ exists
	if _, err := os.Stat("files"); os.IsNotExist(err) {
		os.Mkdir("files", os.ModePerm)
	}

	router.GET("/", func(c *gin.Context) {
		c.HTML(http.StatusOK, "index.html", nil)
	})

	// Serve generated subtitle file for download
	router.GET("/subtitle", func(c *gin.Context) {
		subFile := "files/translated_subtitles.srt"
		if _, err := os.Stat(subFile); os.IsNotExist(err) {
			c.String(http.StatusNotFound, "Subtitle file not found.")
			return
		}
		c.FileAttachment(subFile, "subtitle.srt")
	})

	// Upload and process video
	router.POST("/upload", func(c *gin.Context) {
		file, err := c.FormFile("file")
		if err != nil {
			fmt.Println("FormFile error:", err)
			c.JSON(http.StatusBadRequest, gin.H{"error": "Failed to get file"})
			return
		}

		if ext := filepath.Ext(file.Filename); ext != ".mp4" {
			c.JSON(http.StatusBadRequest, gin.H{"error": "Only .mp4 files allowed"})
			return
		}

		// Save uploaded video to files/
		savePath := "files/input_video.mp4"
		if err := c.SaveUploadedFile(file, savePath); err != nil {
			fmt.Println("SaveUploadedFile error:", err)
			c.JSON(http.StatusInternalServerError, gin.H{"error": "Failed to save file"})
			return
		}

		// Call the Python script in script/
		cmd := exec.Command("python3", "script/generator.py")
		cmd.Stdout = os.Stdout
		cmd.Stderr = os.Stderr

		if err := cmd.Run(); err != nil {
			fmt.Println("Error running generator.py:", err)
			c.JSON(http.StatusInternalServerError, gin.H{"error": "Failed to generate subtitles"})
			return
		}

		// Read generated subtitle
		subtitleFile := "files/translated_subtitles.srt"
		content, err := os.ReadFile(subtitleFile)
		if err != nil {
			fmt.Println("ReadFile error:", err)
			c.JSON(http.StatusInternalServerError, gin.H{"error": "Subtitle file not found"})
			return
		}

		c.JSON(http.StatusOK, gin.H{"subtitle": string(content)})
	})

	router.Run(":8080")
}
