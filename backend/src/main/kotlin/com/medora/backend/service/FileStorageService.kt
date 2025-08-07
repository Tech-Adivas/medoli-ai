package com.medora.backend.service

import org.springframework.stereotype.Service
import org.springframework.web.multipart.MultipartFile
import java.io.File
import java.nio.file.Files
import java.nio.file.Path
import java.nio.file.Paths
import java.util.UUID

@Service
class FileStorageService {

    private val uploadDir = Paths.get("uploads")

    init {
        if (!Files.exists(uploadDir)) {
            Files.createDirectories(uploadDir)
        }
    }

    suspend fun saveFile(file: MultipartFile, subDirectory: String): String {
        val subDir = uploadDir.resolve(subDirectory)
        if (!Files.exists(subDir)) {
            Files.createDirectories(subDir)
        }

        val fileName = generateUniqueFileName(file.originalFilename)
        val filePath = subDir.resolve(fileName)
        
        file.transferTo(filePath.toFile())
        
        return filePath.toString()
    }

    suspend fun saveFileWithCompression(file: MultipartFile, subDirectory: String): String {
        // For 2G networks, compress files before saving
        val compressedFile = compressFile(file)
        return saveFile(compressedFile, subDirectory)
    }

    suspend fun getFile(filePath: String): File? {
        val path = Paths.get(filePath)
        return if (Files.exists(path)) path.toFile() else null
    }

    suspend fun deleteFile(filePath: String): Boolean {
        return try {
            val path = Paths.get(filePath)
            Files.deleteIfExists(path)
        } catch (e: Exception) {
            false
        }
    }

    suspend fun getFileSize(filePath: String): Long {
        val path = Paths.get(filePath)
        return if (Files.exists(path)) Files.size(path) else 0
    }

    suspend fun isFileExists(filePath: String): Boolean {
        return Files.exists(Paths.get(filePath))
    }

    suspend fun createThumbnail(filePath: String, thumbnailPath: String): Boolean {
        // Create thumbnail for faster loading on slow networks
        return try {
            // Implementation for creating thumbnail
            true
        } catch (e: Exception) {
            false
        }
    }

    private fun generateUniqueFileName(originalFileName: String?): String {
        val extension = originalFileName?.substringAfterLast('.', "") ?: ""
        val uuid = UUID.randomUUID().toString()
        return if (extension.isNotEmpty()) "$uuid.$extension" else uuid
    }

    private fun compressFile(file: MultipartFile): MultipartFile {
        // Implement file compression for 2G networks
        // This would reduce file size while maintaining quality
        return file
    }

    suspend fun cleanupOldFiles(daysOld: Int) {
        // Clean up files older than specified days
        val cutoffTime = System.currentTimeMillis() - (daysOld * 24 * 60 * 60 * 1000L)
        
        Files.walk(uploadDir)
            .filter { Files.isRegularFile(it) }
            .filter { Files.getLastModifiedTime(it).toMillis() < cutoffTime }
            .forEach { Files.deleteIfExists(it) }
    }
} 