package com.medora.backend

import org.springframework.boot.autoconfigure.SpringBootApplication
import org.springframework.boot.runApplication

@SpringBootApplication
class MedoraApplication

fun main(args: Array<String>) {
	runApplication<MedoraApplication>(*args)
}
