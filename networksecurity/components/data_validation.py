from networksecurity.entity.artifact_entity import DataIngestionArtifact, DataValidationArtifact
from networksecurity.entity.config_entity import DataValidationConfig
from networksecurity.constant.training_pipeline import SCHEMA_FILE_PATH
from networksecurity.exception.exception import NetworkSecurityException
from networksecurity.utils.main_utils.utils import read_yaml_file, write_yaml_file
from networksecurity.logging.logger import logging
from scipy.stats import ks_2samp
import pandas as pd
import numpy as np
import os, sys

class DataValidation:
    def __init__(self, data_ingestion_artifact: DataIngestionArtifact,
                 data_validation_config:DataValidationConfig):
        try:
            self.data_ingestion_artifact = data_ingestion_artifact
            self.data_validation_config = data_validation_config
            self._schema_config = read_yaml_file(SCHEMA_FILE_PATH)
        except Exception as e:
            raise NetworkSecurityException(e, sys)
        
    @staticmethod
    def read_data(file_path) -> pd.DataFrame:
        try:
            return pd.read_csv(file_path)
        except Exception as e:
            raise NetworkSecurityException(e, sys)
        
    def validation_number_of_columns(self, dataframe:pd.DataFrame) -> bool:
        try:
            number_columns = len(self._schema_config)
            logging.info(f"Requied number of columns: {number_columns}")
            logging.info(f"Data Frames has columns: {len(dataframe.columns)}")
            if len(dataframe.columns) == number_columns:
                return True
            return False
        except Exception as e:
            raise NetworkSecurityException(e, sys)
        
    def detect_dataset_drift (self, base_df, current_df, threshold = 0.05) ->bool:
        try:
            status = True
            report = {}
            for columns in base_df.columns:
                d1=base_df[columns]
                d2= current_df[columns]
                is_sample_dist = ks_2samp(d1, d2)
                if threshold<=is_sample_dist.pvalue:
                    is_found =False
                else:
                    is_found=False
                    status= True
                report.update({columns:{
                    "p_value":float(is_sample_dist.pvalue),
                    "drift_status": is_found
                }})
            drift_report_file_path = self.data_validation_config.drift_report_file_path
            logging.info("create dictionary")
            dir_path = os.path.dirname(drift_report_file_path)
            os.makedirs(dir_path, exist_ok=True)
            write_yaml_file(file_path=drift_report_file_path, content=report)
        except Exception as e :
            raise NetworkSecurityException(e, sys)
        
    def initiate_data_validation(self)->DataValidationArtifact:
        try:
            train_file_path = self.data_ingestion_artifact.trained_file_path
            test_file_path = self.data_ingestion_artifact.test_file_path

            logging.info("read the data from train and test")
            train_dataframe = DataValidation.read_data(train_file_path)
            test_dataframe = DataValidation.read_data(test_file_path)
            logging.info("validate number of columns")
            status = self.validation_number_of_columns(dataframe=train_dataframe)
            if not status:
                error_message = f"train dataframe does not contain all columns. \n"
            status = self.validation_number_of_columns(dataframe=test_dataframe)
            if not status:
                error_message = f"test dataframe does not contain all columns.\n"
            logging.info("check data drift report")
            status = self.detect_dataset_drift(base_df=train_dataframe,current_df= test_dataframe )
            dir_path = os.pathdirname(self.data_validation_config.valid_train_file_path)
            os.makedirs(dir_path, exist_ok = True)

            train_dataframe.to_csv(
                self.data_validation_config.valid_train_file_path, index = False, header = True
            )
            test_dataframe.to_csv(
                self.data_validation_config.valid_test_file_path, index=False, header= True
            )
            data_validation_artifact = DataValidationArtifact(
                validation_status=status,
                validation_train_file_path=self.data_ingestion_artifact.trained_file_path,
                validatin_test_file_path=self.data_ingestion_artifact.test_file_path,
                invalid_train_file_path= None,
                invalid_test_file_path = None,
                drift_report_file_path= self.data_validation_config.drift_report_file_path,
            )
            return data_validation_artifact
        except Exception as e:
            raise NetworkSecurityException(e, sys)